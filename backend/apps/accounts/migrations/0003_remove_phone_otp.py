from django.db import migrations


class Migration(migrations.Migration):
    dependencies = [
        ("accounts", "0002_user_phone_number_user_phone_verified_at_and_more"),
    ]

    operations = [
        migrations.RemoveField(
            model_name="user",
            name="phone_verified_at",
        ),
        migrations.RemoveField(
            model_name="user",
            name="phone_number",
        ),
        migrations.RunSQL(
            sql="DROP TABLE IF EXISTS otp_otpchallenge",
            reverse_sql=migrations.RunSQL.noop,
        ),
    ]
