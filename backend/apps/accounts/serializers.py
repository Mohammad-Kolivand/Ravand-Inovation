from rest_framework import serializers
from drf_spectacular.utils import extend_schema_field
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.contrib.auth.password_validation import validate_password

from apps.accounts.roles import ROLE_DEFINITIONS, ROLE_GROUP_PREFIX, get_role_group_name

User = get_user_model()


class UserSerializer(serializers.ModelSerializer):
    roles = serializers.SerializerMethodField()

    def get_roles(self, user) -> list[str]:
        if user.is_superuser:
            return ["Director"]
        group_names = user.groups.filter(
            name__startswith=ROLE_GROUP_PREFIX
        ).values_list("name", flat=True)
        return sorted({
            name[len(ROLE_GROUP_PREFIX):]
            for name in group_names
            if name[len(ROLE_GROUP_PREFIX):] in ROLE_DEFINITIONS
            and name[len(ROLE_GROUP_PREFIX):] != "Director"
        })

    class Meta:
        model = User
        fields = [
            "id",
            "username",
            "email",
            "email_verified",
            "first_name",
            "last_name",
            "must_change_password",
            "roles",
            "last_login",
            "date_joined",
        ]
        read_only_fields = [
            "id",
            "email",
            "email_verified",
            "must_change_password",
            "last_login",
            "date_joined",
        ]


class UserCreateSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, validators=[validate_password])
    password_confirm = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'password', 'password_confirm']

    def validate(self, attrs):
        if attrs['password'] != attrs['password_confirm']:
            raise serializers.ValidationError({'password_confirm': 'Passwords do not match.'})
        return attrs

    def create(self, validated_data):
        validated_data.pop('password_confirm')
        password = validated_data.pop('password')
        user = User(**validated_data)
        user.set_password(password)
        user.save()
        return user


class ChangePasswordSerializer(serializers.Serializer):
    old_password = serializers.CharField(write_only=True)
    new_password = serializers.CharField(write_only=True, validators=[validate_password])

    def validate_old_password(self, value):
        if not self.context['request'].user.check_password(value):
            raise serializers.ValidationError('Current password is incorrect.')
        return value


class UpdateProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['username', 'email', 'first_name', 'last_name']

    def validate_username(self, value):
        if User.objects.filter(username=value).exclude(pk=self.instance.pk).exists():
            raise serializers.ValidationError('Username already exists.')
        return value

    def validate_roles(self, value):
        if self.instance and self.instance.is_superuser and value != ["Director"]:
            raise serializers.ValidationError("The primary superuser must retain Director access.")
        return value

    def validate_email(self, value):
        if User.objects.filter(email=value).exclude(pk=self.instance.pk).exists():
            raise serializers.ValidationError('Email already exists.')
        return value


class RegisterSerializer(serializers.ModelSerializer):
    email = serializers.EmailField(required=True)
    password = serializers.CharField(write_only=True, validators=[validate_password])
    password_confirm = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = ["username", "email", "password", "password_confirm"]

    def validate_email(self, value):
        value = value.strip().lower()
        if User.objects.filter(email__iexact=value).exists():
            raise serializers.ValidationError("An account with this email already exists.")
        return value

    def validate(self, attrs):
        if attrs["password"] != attrs["password_confirm"]:
            raise serializers.ValidationError(
                {"password_confirm": "Passwords do not match."}
            )
        return attrs

    def create(self, validated_data):
        validated_data.pop("password_confirm")
        password = validated_data.pop("password")
        return User.objects.create_user(password=password, **validated_data)


class RegisterResponseSerializer(serializers.Serializer):
    success = serializers.BooleanField()
    data = UserSerializer()
    message = serializers.CharField()


class LoginSerializer(serializers.Serializer):
    username = serializers.CharField(help_text="Username or email address.")
    password = serializers.CharField()


class LoginTokenSerializer(serializers.Serializer):
    access = serializers.CharField()
    refresh = serializers.CharField()
    access_lifetime = serializers.IntegerField()
    refresh_lifetime = serializers.IntegerField()


class LoginDataSerializer(serializers.Serializer):
    user = UserSerializer()
    tokens = LoginTokenSerializer()
    csrf_token = serializers.CharField()


class LoginResponseSerializer(serializers.Serializer):
    success = serializers.BooleanField()
    data = LoginDataSerializer(allow_null=True)
    message = serializers.CharField()


class LogoutRequestSerializer(serializers.Serializer):
    refresh = serializers.CharField(required=False, allow_blank=False)


class APIMessageResponseSerializer(serializers.Serializer):
    success = serializers.BooleanField()
    data = serializers.JSONField(allow_null=True)
    message = serializers.CharField()


@extend_schema_field(serializers.ListField(child=serializers.CharField()))
class UserRolesField(serializers.Field):
    def to_representation(self, user):
        if user.is_superuser:
            return ["Director"]
        role_names = user.groups.filter(name__startswith=ROLE_GROUP_PREFIX).values_list("name", flat=True)
        return sorted({
            name[len(ROLE_GROUP_PREFIX):]
            for name in role_names
            if name[len(ROLE_GROUP_PREFIX):] in ROLE_DEFINITIONS
            and name[len(ROLE_GROUP_PREFIX):] != "Director"
        })

    def to_internal_value(self, data):
        if not isinstance(data, list):
            raise serializers.ValidationError("Roles must be a list.")

        invalid_roles = sorted(set(data) - set(ROLE_DEFINITIONS))
        if invalid_roles:
            raise serializers.ValidationError({"invalid_roles": invalid_roles})

        roles = list(dict.fromkeys(data))
        if len(roles) > 1:
            raise serializers.ValidationError("A staff account can have only one role.")
        if "Director" in roles:
            raise serializers.ValidationError("Director access is reserved for the provisioned primary administrator.")
        return roles


class AdminUserSerializer(serializers.ModelSerializer):
    roles = UserRolesField(required=False)

    class Meta:
        model = User
        fields = [
            "id",
            "username",
            "email",
            "email_verified",
            "first_name",
            "last_name",
            "is_active",
            "must_change_password",
            "roles",
            "last_login",
            "date_joined",
        ]
        read_only_fields = [
            "id",
            "email_verified",
            "last_login",
            "date_joined",
        ]

    def validate_email(self, value):
        value = value.strip().lower()
        if User.objects.filter(email__iexact=value).exclude(pk=self.instance.pk).exists():
            raise serializers.ValidationError("An account with this email already exists.")
        return value

    def update(self, instance, validated_data):
        roles = validated_data.pop("roles", None)
        new_email = validated_data.get("email")
        if new_email and new_email.lower() != (instance.email or "").lower():
            instance.email_verified = False

        for field, value in validated_data.items():
            setattr(instance, field, value)

        instance.save()

        if roles is not None:
            groups = [
                Group.objects.get_or_create(name=get_role_group_name(role))[0]
                for role in roles
            ]
            instance.groups.set(groups)

        return instance


class AdminUserCreateSerializer(serializers.ModelSerializer):
    email = serializers.EmailField(required=True)
    password = serializers.CharField(
        write_only=True,
        validators=[validate_password],
    )
    password_confirm = serializers.CharField(write_only=True)
    roles = UserRolesField(required=False)

    class Meta:
        model = User
        fields = [
            "id",
            "username",
            "email",
            "first_name",
            "last_name",
            "password",
            "password_confirm",
            "is_active",
            "roles",
        ]
        read_only_fields = ["id"]

    def validate_email(self, value):
        value = value.strip().lower()
        if User.objects.filter(email__iexact=value).exists():
            raise serializers.ValidationError("An account with this email already exists.")
        return value

    def validate(self, attrs):
        if attrs["password"] != attrs["password_confirm"]:
            raise serializers.ValidationError(
                {"password_confirm": "Passwords do not match."}
            )
        return attrs

    def create(self, validated_data):
        validated_data.pop("password_confirm")
        password = validated_data.pop("password")
        roles = validated_data.pop("roles", [])
        user = User.objects.create_user(password=password, **validated_data)

        groups = [
            Group.objects.get_or_create(name=get_role_group_name(role))[0]
            for role in roles
        ]
        user.groups.set(groups)
        user.must_change_password = True
        user.save(update_fields=["must_change_password"])
        return user
