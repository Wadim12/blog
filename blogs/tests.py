from datetime import timedelta

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from .models import BlogPost

User = get_user_model()
PASSWORD = "S0me-Str0ng-pass!"


class BlogBaseTestCase(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.alice = User.objects.create_user("alice", password=PASSWORD)
        cls.bob = User.objects.create_user("bob", password=PASSWORD)


class IndexTests(BlogBaseTestCase):
    def test_empty_state(self):
        response = self.client.get(reverse("blogs:index"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Пока нет ни одной публикации")

    def test_posts_ordered_newest_first(self):
        old = BlogPost.objects.create(title="Старая", text="t", owner=self.alice)
        new = BlogPost.objects.create(title="Новая", text="t", owner=self.alice)
        BlogPost.objects.filter(pk=old.pk).update(date_added=timezone.now() - timedelta(days=2))
        response = self.client.get(reverse("blogs:index"))
        self.assertEqual(list(response.context["posts"]), [new, old])

    def test_anonymous_can_read_without_login(self):
        BlogPost.objects.create(title="Публичная", text="текст", owner=self.alice)
        response = self.client.get(reverse("blogs:index"))
        self.assertContains(response, "Публичная")
        self.assertContains(response, "alice")
        self.assertNotContains(response, reverse("blogs:new_post"))

    def test_edit_link_only_for_author(self):
        post = BlogPost.objects.create(title="Моя", text="t", owner=self.alice)
        edit_url = reverse("blogs:edit_post", args=[post.id])
        self.client.login(username="alice", password=PASSWORD)
        self.assertContains(self.client.get(reverse("blogs:index")), edit_url)
        self.client.login(username="bob", password=PASSWORD)
        self.assertNotContains(self.client.get(reverse("blogs:index")), edit_url)


class CreatePostTests(BlogBaseTestCase):
    def test_anonymous_cannot_create(self):
        url = reverse("blogs:new_post")
        response = self.client.get(url)
        self.assertRedirects(response, f"{reverse('users:login')}?next={url}")
        self.client.post(url, {"title": "x", "text": "y"})
        self.assertEqual(BlogPost.objects.count(), 0)

    def test_owner_assigned_automatically(self):
        self.client.login(username="alice", password=PASSWORD)
        response = self.client.post(
            reverse("blogs:new_post"),
            {"title": "Заголовок", "text": "Текст", "owner": self.bob.id},
        )
        self.assertRedirects(response, reverse("blogs:index"))
        post = BlogPost.objects.get()
        self.assertEqual(post.owner, self.alice)

    def test_str_returns_title(self):
        post = BlogPost.objects.create(title="Hello", text="t", owner=self.alice)
        self.assertEqual(str(post), "Hello")


class EditPostTests(BlogBaseTestCase):
    def setUp(self):
        self.post = BlogPost.objects.create(title="Было", text="старый", owner=self.alice)
        self.url = reverse("blogs:edit_post", args=[self.post.id])

    def test_author_can_edit(self):
        self.client.login(username="alice", password=PASSWORD)
        response = self.client.post(self.url, {"title": "Стало", "text": "новый"})
        self.assertRedirects(response, reverse("blogs:index"))
        self.post.refresh_from_db()
        self.assertEqual(self.post.title, "Стало")
        self.assertEqual(self.post.text, "новый")

    def test_other_user_gets_404(self):
        self.client.login(username="bob", password=PASSWORD)
        self.assertEqual(self.client.get(self.url).status_code, 404)
        response = self.client.post(self.url, {"title": "Взлом", "text": "x"})
        self.assertEqual(response.status_code, 404)
        self.post.refresh_from_db()
        self.assertEqual(self.post.title, "Было")

    def test_owner_cannot_be_changed_by_post(self):
        self.client.login(username="alice", password=PASSWORD)
        self.client.post(self.url, {"title": "Т", "text": "т", "owner": self.bob.id})
        self.post.refresh_from_db()
        self.assertEqual(self.post.owner, self.alice)

    def test_missing_id_returns_404(self):
        self.client.login(username="alice", password=PASSWORD)
        response = self.client.get(reverse("blogs:edit_post", args=[99999]))
        self.assertEqual(response.status_code, 404)

    def test_anonymous_redirected_to_login(self):
        response = self.client.get(self.url)
        self.assertRedirects(response, f"{reverse('users:login')}?next={self.url}")


class UsersTests(BlogBaseTestCase):
    def test_registration_logs_user_in(self):
        response = self.client.post(
            reverse("users:register"),
            {"username": "carol", "password1": PASSWORD, "password2": PASSWORD},
            follow=True,
        )
        self.assertTrue(User.objects.filter(username="carol").exists())
        self.assertRedirects(response, reverse("blogs:index"))
        self.assertContains(response, "carol")

    def test_registration_invalid(self):
        response = self.client.post(
            reverse("users:register"),
            {"username": "carol", "password1": PASSWORD, "password2": "другой"},
        )
        self.assertEqual(response.status_code, 200)
        self.assertFalse(User.objects.filter(username="carol").exists())

    def test_logout_only_via_post(self):
        self.client.login(username="alice", password=PASSWORD)
        response = self.client.get(reverse("users:logout"))
        self.assertEqual(response.status_code, 405)
        self.assertIn("_auth_user_id", self.client.session)
        response = self.client.post(reverse("users:logout"))
        self.assertRedirects(response, reverse("blogs:index"))
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_login_shows_username(self):
        response = self.client.post(
            reverse("users:login"), {"username": "alice", "password": PASSWORD}, follow=True
        )
        self.assertRedirects(response, reverse("blogs:index"))
        self.assertContains(response, "alice")
