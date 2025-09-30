"""
URL configuration for mysite project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import include,path
# Thay vì tạo file urls thông thường để trả response cho client từ djangorestframework ta sẽ sử dụng router
# để map các HTTP method với các viewset đã tạo 
from rest_framework import routers
from django.conf.urls.static import static
from django.conf import settings
from check_record.views import CheckRecordViewSet
from user.views import UserViewSet
# Cả SimpleRouter và DefaultRouter đều là router tự động trong DRF, dùng để:

# Tự động tạo các URL route (RESTful) từ ViewSet.

# Không cần viết thủ công urlpatterns.
# Bạn muốn có một endpoint gốc liệt kê tất cả API	 =>   DefaultRouter
# Bạn muốn kiểm soát hoàn toàn endpoint (tối giản) =>	SimpleRouter

# router = routers.DefaultRouter()
router = routers.SimpleRouter()
# Register the MovieViewSet with the router
# r là thể hiện raw string trong python, nó sẽ không xử lí các ký tự đặc biệt như \n, \t, v.v.
# Vì vậy, khi sử dụng r"movies", nó sẽ giữ nguyên chuỗi "movies" mà không cần phải escape các ký tự đặc biệt.
# khi đăng kí một viewset mới ta cần chỉ định basename cho nó, nếu không sẽ báo lỗi
# basename là tên định danh cho viewset, giúp Django xác định URL và tên của các endpoint.
router.register(r"record",CheckRecordViewSet,basename="record")
router.register(r"api/users",UserViewSet,basename="user")
urlpatterns = [
    path("",include(router.urls)),
    path('admin/', admin.site.urls),
    path("api/",include("user.urls")),
    path("api/",include("check_record.urls")),
   
    # Login
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
