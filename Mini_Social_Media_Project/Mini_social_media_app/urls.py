from django.urls import path
from . import views

app_name = "Mini_social_media_app"

urlpatterns = [
    path("", views.DashBoardView.as_view(), name="dashboard"),
    path("login/", views.LogInView.as_view(), name="login"),
    path("logout/", views.LogOutView.as_view(), name="logout"),
    path("register/", views.RegisterView.as_view(), name="register"),
    path("post/create/", views.PostCreateView.as_view(), name="create"),
    path("post/update/<int:pk>/", views.PostUpdateView.as_view(), name="update"),
    path("post/delete/<int:pk>/", views.PostDeleteView.as_view(), name="delete"),
    path("profile/", views.ProfileView.as_view(), name="profile"),
    path("profile/update/", views.ProfileUpdateView.as_view(), name="profile_update"),
    path("search/", views.UserSearchView.as_view(), name="user_search"),
    path("friend/request/add/<int:pk>/", views.AddFriendView.as_view(), name="add_friend"),
    path("friend/request/accept/<int:pk>/", views.AcceptFriendRequestView.as_view(), name="accept_friend"),
    path("friend/request/reject/<int:pk>/", views.RejectFriendRequestView.as_view(), name="reject_friend"),
    path("follow/<int:pk>/", views.FollowingView.as_view(), name="following"),
    path("profile/<int:pk>/", views.ViewProfileView.as_view(), name="view_profile")
]