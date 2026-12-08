from django.db import migrations


class Migration(migrations.Migration):
    dependencies = [('EIS', '0011_alter_userprofile_user')]
    operations = [migrations.SeparateDatabaseAndState(
        database_operations=[],
        state_operations=[migrations.DeleteModel(name='Course'), migrations.DeleteModel(name='Category'), migrations.DeleteModel(name='UserProfile')],
    )]
