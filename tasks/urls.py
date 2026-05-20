from django.urls import path
from . import views

urlpatterns = [
    path('', views.habit_list),
    path('add/', views.add_habit),
    path('done/<int:habit_id>/', views.done_habit),
    path('delete/<int:habit_id>/', views.delete_habit),
    path('register/', views.register),
    path('assistant/', views.assistant),
]