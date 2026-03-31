from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import TemplateView, ListView, FormView, CreateView, UpdateView, DeleteView
from django.views import View
from django.shortcuts import redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.core.exceptions import PermissionDenied
from django.urls import reverse_lazy
from django.db.models import Q
from . import models
from .forms import LogInForm

# DashboardView
class DashBoardView(LoginRequiredMixin, TemplateView):
    template_name = "Mini_social_media_app/dashboard.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        profile, _ = models.Profile.objects.get_or_create(user=self.request.user)
        posts = models.Post.objects.filter(
            author__in=[profile] + list(profile.friends.all())
        ).order_by('-date')
        context["profile"] = profile
        context["posts"] = posts
        context["current_page"] = "dashboard"
        return context
    
# RegisterView
class RegisterView(CreateView):
    model = models.CustomUser
    fields = ["first_name", "last_name", "email", "date_of_birth", "gender", "password"]
    template_name = "Mini_social_media_app/register.html"
    success_url = reverse_lazy("Mini_social_media_app:login")

    def form_valid(self, form):
        user = form.save(commit=False)
        password = self.request.POST.get("password")
        if password:
            user.set_password(password)
        user.save()
        models.Profile.objects.create(user=user)
        self.object = user
        return redirect(self.success_url)

# LoginView
class LogInView(FormView):
    form_class = LogInForm
    template_name = "Mini_social_media_app/login.html"
    success_url = reverse_lazy("Mini_social_media_app:dashboard")

    def form_valid(self, form):
        email = form.cleaned_data["email"]
        password = form.cleaned_data["password"]
        user = authenticate(self.request, email=email, password=password)
        if user:
            login(self.request, user)
            models.UserSession.objects.get_or_create(user=user)
            return super().form_valid(form)
        form.add_error(None, "Invalid email or password")
        return self.form_invalid(form)

# LogoutView
class LogOutView(View):


    def get(self, request):
        logout(request)
        return redirect("Mini_social_media_app:login")

# PostCreateView
class PostCreateView(LoginRequiredMixin, CreateView):
    model = models.Post
    fields = ["title", "description"]
    template_name = "Mini_social_media_app/post_create.html"
    success_url = reverse_lazy("Mini_social_media_app:profile")

    def form_valid(self, form):
        form.instance.author = self.request.user.profile
        return super().form_valid(form)

# PostUpdateView
class PostUpdateView(LoginRequiredMixin, UpdateView):
    model = models.Post
    fields = ["title", "description"]
    template_name = "Mini_social_media_app/post_update.html"
    pk_url_kwarg = "pk"
    success_url = reverse_lazy("Mini_social_media_app:profile")

# PostDeleteView
class PostDeleteView(LoginRequiredMixin, DeleteView):
    model = models.Post
    template_name = "Mini_social_media_app/post_delete.html"
    pk_url_kwarg = "pk"
    success_url = reverse_lazy("Mini_social_media_app:profile")

    def get_object(self, queryset=None):
        post = super().get_object(queryset)
        if post.author != self.request.user.profile:
            raise PermissionDenied
        return post

# ProfileView
class ProfileView(LoginRequiredMixin, TemplateView):
    template_name = "Mini_social_media_app/profile.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        profile, _ = models.Profile.objects.get_or_create(user=self.request.user)
        context["profile"] = profile
        context["posts"] = profile.posts.all()
        context["friends"] = profile.friends.all()
        context["following"] = profile.following.all()
        context["pending_requests"] = self.request.user.received_requests.filter(accepted=False)
        context["current_page"] = "profile"
        return context

# ViewProfileView
class ViewProfileView(LoginRequiredMixin, TemplateView):
    template_name = "Mini_social_media_app/view_profile.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = get_object_or_404(models.CustomUser, pk=self.kwargs["pk"])
        profile = user.profile
        context["profile"] = profile
        context["posts"] = profile.posts.all()
        return context

# ProfileUpdateView
class ProfileUpdateView(LoginRequiredMixin, UpdateView):
    model = models.Profile
    fields = ["bio", "profile_picture"]
    template_name = "Mini_social_media_app/update_profile.html"
    success_url = reverse_lazy("Mini_social_media_app:profile")

    def get_object(self, *args, **kwargs):
        return self.request.user.profile

# FriendrequestView
class AddFriendView(LoginRequiredMixin, View):


    def post(self, request, pk):
        sender = request.user
        receiver_user = get_object_or_404(models.CustomUser, pk=pk)
        if sender != receiver_user and not models.FriendRequest.objects.filter(sender=sender, receiver=receiver_user).exists():
            models.FriendRequest.objects.create(sender=sender, receiver=receiver_user)
        return redirect("Mini_social_media_app:user_search")


# AcceptFriendRequestView
class AcceptFriendRequestView(LoginRequiredMixin, View):


    def post(self, request, pk, *args, **kwargs):
        friend_request = get_object_or_404(models.FriendRequest, id=pk, receiver=request.user)
        friend_request.accepted = True
        friend_request.save()

        sender_profile = friend_request.sender.profile
        receiver_profile = request.user.profile
        sender_profile.friends.add(receiver_profile)
        receiver_profile.friends.add(sender_profile)

        return redirect('Mini_social_media_app:profile')


# RejectFriendRequestView
class RejectFriendRequestView(LoginRequiredMixin, View):
    
    def post(self, request, pk, *args, **kwargs):
        friend_request = get_object_or_404(models.FriendRequest, id=pk, receiver=request.user)
        friend_request.delete()
        return redirect('Mini_social_media_app:profile')

# FollowingView
class FollowingView(LoginRequiredMixin, View):

    
    def post(self, request, pk):
        target = get_object_or_404(models.Profile, pk=pk)

        if target != request.user.profile:
            if not request.user.profile.following.filter(pk=target.pk).exists():
                request.user.profile.following.add(target)

        return redirect("Mini_social_media_app:profile")

# UserSearchView
class UserSearchView(LoginRequiredMixin, ListView):
    model = models.Profile
    template_name = "Mini_social_media_app/user_search.html"
    context_object_name = "profiles"

    def get_queryset(self):
        q = self.request.GET.get("q")
        if q:
            return models.Profile.objects.filter(
                Q(user__first_name__icontains=q) |
                Q(user__last_name__icontains=q)
            ).exclude(user=self.request.user)
        return models.Profile.objects.exclude(user=self.request.user)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user

        context["friend_ids"] = user.profile.friends.values_list("user_id", flat=True)
        context["following_ids"] = user.profile.following.values_list("user_id", flat=True)

        context["sent_request_ids"] = models.FriendRequest.objects.filter(
            sender=user, accepted=False
        ).values_list("receiver_id", flat=True)

        return context