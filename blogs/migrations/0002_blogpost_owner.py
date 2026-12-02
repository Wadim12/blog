import django.db.models.deletion
from django.conf import settings
from django.db import migrations, models


def assign_owner(apps, schema_editor):
    """Назначаем существующим записям существующего пользователя (разовое значение
    только на время миграции, постоянного default в модели нет)."""
    BlogPost = apps.get_model("blogs", "BlogPost")
    User = apps.get_model(*settings.AUTH_USER_MODEL.split("."))
    orphans = BlogPost.objects.filter(owner__isnull=True)
    if not orphans.exists():
        return
    owner = User.objects.order_by("id").first()
    if owner is None:
        raise RuntimeError(
            "Есть публикации без автора, но нет ни одного пользователя. "
            "Создайте суперпользователя и повторите миграцию."
        )
    orphans.update(owner=owner)


class Migration(migrations.Migration):
    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
        ("blogs", "0001_initial"),
    ]

    operations = [
        migrations.AddField(
            model_name="blogpost",
            name="owner",
            field=models.ForeignKey(
                null=True,
                on_delete=django.db.models.deletion.CASCADE,
                related_name="posts",
                to=settings.AUTH_USER_MODEL,
                verbose_name="Автор",
            ),
        ),
        migrations.RunPython(assign_owner, migrations.RunPython.noop),
        migrations.AlterField(
            model_name="blogpost",
            name="owner",
            field=models.ForeignKey(
                on_delete=django.db.models.deletion.CASCADE,
                related_name="posts",
                to=settings.AUTH_USER_MODEL,
                verbose_name="Автор",
            ),
        ),
    ]
