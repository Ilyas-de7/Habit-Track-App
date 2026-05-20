from django.contrib import admin
from django.urls import path, include

from django.contrib.auth import views as auth_views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('tasks.urls')),
]

urlpatterns += [
    path('login/', auth_views.LoginView.as_view(template_name='tasks/login.html')),
    path('logout/', auth_views.LogoutView.as_view()),
]
