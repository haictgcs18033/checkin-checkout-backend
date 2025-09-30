
from django.urls import include,path
from . import views
app_name = "user"
urlpatterns = [
    path("user/<int:user_id>/",views.get_user,name = "user_detail"),
    path("user/<int:user_id>/update/",views.update_profile,name = "update_profile"),
    path("login/",views.login_view,name="login"),
    path("logout/",views.logout_view,name="logout"),
    path("send-email/",views.password_reset_mail,name="send-email"),
    path("reset-password/",views.api_reset_password,name="reset_password"),
    path("change-password/",views.change_password,name="change_password"),
    path("user/<int:user_id>",views.delete_user,name = "delete_user"),
    path("user/create-user",views.create_user,name = "create_user"),
    path("user/get-all-user/",views.get_all_user,name = "get-all-user"),
    path("user/search-users/",views.search_user,name = "search_user")
] 