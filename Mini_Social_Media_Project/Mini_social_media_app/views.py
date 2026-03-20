from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin #import mixins 

from django.views.generic import TemplateView, FormView, CreateView, UpdateView, DeleteView #import views

from .forms import LogInForm #import forms

from . import models #import models

from django.views import View #import base view class

from django.contrib.auth import login, logout, authenticate #import authentication classes 

from django.shortcuts import redirect #import redirect

#DashBoard view part 
class DashBoardView(LoginRequiredMixin, TemplateView):
    login_url = "LogIn"
    template_name = "Mini_social_media_app/DashBoard.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user
        context["user_session"] = models.UserSession.objects.filter(user=user).first()

        return context

# end of DashBoard view

#RegisterView class
class RegisterView(CreateView):
    model = models.CustomUser
    fields = ["first_name", "last_name", "email", "date_of_birth", "gender", "password"]
    template_name = "Mini_social_media_app/Register.html"
    success_url = "/LogIn/"

    def form_valid(self, form):
        user = form.save(commit=False)
        password = self.request.POST.get("password")
        if password:
            user.set_password(password)  
        user.save()
        return super().form_valid(form)
#end of Register view

#LogIn view class
class LogInView(FormView):
    form_class = LogInForm
    template_name = "Mini_social_media_app/LogIn.html"
    success_url = "/"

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
        
#end of LogIn view

#LogOut View class
class LogOutView(View):
    
    def get(self, request):
        logout(request)
        return redirect("LogIn")

#end of LogOut View


