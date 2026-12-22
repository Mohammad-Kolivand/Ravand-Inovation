from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("contact", "0001_initial")]
    operations = [
        migrations.AddField(model_name="contactmessage", name="request_type", field=models.CharField(choices=[("general", "General contact"), ("consultation", "Consultation")], db_index=True, default="general", max_length=20)),
        migrations.AddField(model_name="contactmessage", name="activity_domain", field=models.CharField(blank=True, choices=[("technology-equipment-infrastructure", "Technology Equipment & Infrastructure"), ("licenses-software-solutions", "Licenses & Software Solutions"), ("technical-services", "Technical Services"), ("technology-consulting-solutions", "Technology Consulting & Solutions"), ("permits-regulatory-services", "Permits & Regulatory Services"), ("custom-software-development", "Custom Software Development")], db_index=True, default="", max_length=80)),
        migrations.AddIndex(model_name="contactmessage", index=models.Index(fields=["request_type", "created_at"], name="contact_type_date")),
    ]
