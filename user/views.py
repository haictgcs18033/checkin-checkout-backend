from django.shortcuts import render
from django.contrib.auth.models import User
from rest_framework.response import Response
from rest_framework import status,viewsets,filters
from rest_framework.decorators import api_view,permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.pagination import PageNumberPagination
from .serializer import UserSerializer
from .serializer import ProfileSerializer
from .models import Profile
from django.contrib.auth import authenticate
from rest_framework_simplejwt.tokens import RefreshToken
# email sent の import package
from django.contrib.auth.tokens import default_token_generator
from django.utils.http import urlsafe_base64_encode
# for encode user id we use force_bytes
from django.utils.encoding import force_bytes
from django.core.mail import send_mail
# for decode (encode Id) we use force_str
from django.utils.encoding import force_str
from django.utils.http import urlsafe_base64_decode
import string
import secrets
import math
# In Django, Q is a class used to build complex queries with OR, AND, and NOT logic. 
# Normally, filter() applies AND logic between conditions, but Q allows you to combine 
# conditions in flexible ways.
from django.db.models import Q
# Create your views here.
class UserViewSet(viewsets.ModelViewSet):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    # Ascending Order
    # http://localhost:8000/api/users/?page=1&ordering=email
    # Descending Order (them dau - vao field minh muon sort)
    # http://localhost:8000/api/users/?page=1&ordering=-email
    # For order
    filter_backends = [filters.OrderingFilter]
    ordering_fields = ["username", "email", "date_joined"]  # allowed fields
    ordering = ["username"]  # default sort

@api_view(["PATCH"])
def update_profile(request,user_id):
    try:
        user = User.objects.get(pk = user_id)
        profile = user.profile
    except User.DoesNotExist:
        return Response({"error":"User doesn't exist"},status=status.HTTP_404_NOT_FOUND)
    except Profile.DoesNotExist:
        return Response({"error":"Profile doesn't exist"},status=status.HTTP_404_NOT_FOUND)
     # 1️⃣ Update User fields if present
    user_data = {}
    for field in ["username","email","is_superuser","first_name","is_active","last_name","profile"]:
        if field in request.data:
            user_data[field] = request.data[field]
        if user_data:
            user_serializer = UserSerializer(user, data=user_data, partial=True)
            if user_serializer.is_valid():
                user_serializer.save()
            else:
                return Response(user_serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        # 2️⃣ Update Profile fields      
    user_update_serializer = ProfileSerializer(profile,data = request.data,partial=True)
    if user_update_serializer.is_valid():
        user_update_serializer.save()
        return Response(user_update_serializer.data, status=status.HTTP_200_OK)
    return Response(user_update_serializer.errors, status=status.HTTP_400_BAD_REQUEST)
@api_view(["POST"])
@permission_classes([AllowAny])  # <--- makes this endpoint public
def login_view(request):
    email = request.data.get("email")
    password = request.data.get("password")
    user = authenticate(username = email,password = password)
    if user is not None:
        refresh = RefreshToken.for_user(user)
        return Response({
            "refesh_token":str(refresh),
            "access_token":str(refresh.access_token),
            "username": user.first_name + user.last_name,
            "user_id" : user.id,
            "role": user.is_superuser
        })
    else:
        return Response({"error":"User is not found"},status=status.HTTP_401_UNAUTHORIZED)
@api_view(["POST"])
@permission_classes([AllowAny])
def logout_view(request):
    try:
        refresh_token = request.data.get("refresh_token")
        token = RefreshToken(refresh_token)
        token.blacklist()
        return Response({"message":"Logout Successfully"},status=status.HTTP_200_OK)
    except Exception as e:
        return Response({"error":str(e)},status=status.HTTP_400_BAD_REQUEST)
@api_view(["POST"])
@permission_classes([AllowAny]) 
def password_reset_mail(request):
    email = request.data.get("email")
    try:
        user = User.objects.get(email=email)
    except User.DoesNotExist:
        return Response({"error": "Email not found"}, status=404)

    token = default_token_generator.make_token(user)
    # for securing data of user we need to encode user ID
    uid = urlsafe_base64_encode(force_bytes(user.pk))
    reset_link = f"http://localhost:5173/reset-password/{uid}/{token}/"

    send_mail(
        "Password Reset Request",
        f"Click this link to reset your password: {reset_link}",
        "no-reply@yourdomain.com",
        [user.email],
        fail_silently=False,
    )

    return Response({"message": "Success"})
@api_view(["POST"])
@permission_classes([AllowAny]) 
def api_reset_password(request):
    uid = request.data.get("uid")
    token = request.data.get("token")
    new_password = request.data.get("new_password")
    if not uid or not token or not new_password:
        return Response({"error":"uid, token and new_password are required"},status=status.HTTP_400_BAD_REQUEST)
    try:
        # if we receive the encode uid from email we need to decode it into raw id for getting user information
        uid = force_str(urlsafe_base64_decode(uid))
        user = User.objects.get(pk= uid)
    except (TypeError, ValueError, OverflowError, User.DoesNotExist):
        return Response({"error": "Invalid uid"}, status=status.HTTP_400_BAD_REQUEST)
    if not default_token_generator.check_token(user,token):
        return Response({"error":"Invalid or expired token"},status=status.HTTP_400_BAD_REQUEST)
    user.set_password(new_password)
    user.save()
    return Response({"message":"Update Password Successfully"},status=status.HTTP_200_OK)
@api_view(["POST"])
def change_password(request):
    # requesr.user is set based on the credential from token we attach to header and send
    user = request.user
    current_password = request.data.get("current_password")
    new_password = request.data.get("new_password")
    if not current_password or not new_password:
        return Response({"error":"current_password and new_password are required"},status=status.HTTP_400_BAD_REQUEST)
    if not user.check_password(current_password):
        return Response({"error":"The password is incorrect"},status=status.HTTP_400_BAD_REQUEST)
    user.set_password(new_password)
    user.save()
    return Response({"message":"Update Password Successfullu"},status=status.HTTP_200_OK)
class UserPagination(PageNumberPagination):
    page_size = 3
    page_size_query_param = 'page_size'
@api_view(["GET"])
def get_all_user(request):
    user = User.objects.all()
    paginator = UserPagination()
    page = paginator.paginate_queryset(user, request)
    user_serializer = UserSerializer(page,many = True)
    total_items = paginator.page.paginator.count
    page_size = paginator.page_size
    total_pages = math.ceil(total_items / page_size)
    return Response({
        "count": total_items,
        "total_pages": total_pages,
        "next": paginator.get_next_link(),
        "previous": paginator.get_previous_link(),
        "results": user_serializer.data
    },status=status.HTTP_200_OK)
@api_view(["GET"])
def get_user(request,user_id):
    user = User.objects.get(pk=user_id)
    print("Checking user",user.__dict__)
    user_serializer = UserSerializer(user)
    return Response(user_serializer.data , status=status.HTTP_200_OK)       
@api_view(["POST"])
def create_user(request):
    try:
        user_data = {}
        for field in ["email","first_name","last_name","is_superuser","is_active"]:
            if field in request.data:
                user_data[field] = request.data[field]
        # Create user
        user = User.objects.create(
            username = str(user_data.get("first_name") or "") + " " + str(user_data.get("last_name") or ""),
            email = user_data.get("email"),
            first_name = user_data.get("first_name"),
            last_name = user_data.get("last_name"),
            is_superuser = user_data.get("is_superuser",False)
        )
    #    Random Password
        password = string.ascii_letters + string.digits
        password_length = 8
        password = ''.join(secrets.choice(password) for _ in range(password_length))
        # set password will hash the data and store hash password to database
        user.set_password(password)
        user.save()
        # Create Profile
        profile_data = {}
        for field in ["image_profile", "department","country","postal_code","address","city","position"]:
            if field in request.data:
                profile_data[field] = request.data[field]
        
        # **profile_data trong Python là cú pháp để giải nén các thuộc tính trong dictionary
        # giống với ...spead trong javascript
        # profile_data = {
        #    "phone": "0901234567",
        #   "address": "Tokyo"
        #}
        # Neu goi : Profile.objects.create(user=user, **profile_data)
        # Python sẽ tự “giải nén” dictionary này thành: Profile.objects.create(user=user, phone="0901234567", address="Tokyo")
          # 4️⃣ Tạo hoặc cập nhật profile an toàn
        profile, created = Profile.objects.get_or_create(user=user, defaults=profile_data)
        if not created:
            # nếu profile đã tồn tại → cập nhật các field
            for key, value in profile_data.items():
                setattr(profile, key, value)
            profile.save()
        send_mail(
        "Account create successfully",
        f"システムにログインするため、以下のリンクにアクセスしてください。\n メール：{user.email} \n パスワード：{password} \n http://localhost:5173/login",
         "no-reply@yourdomain.com",
        [user.email],
        fail_silently=False,
        )
        return Response({"message" : "Create user successfully"},status=status.HTTP_200_OK)
    except Exception as e:
        return Response(
            {"error": str(e)},
            status=status.HTTP_400_BAD_REQUEST,
        )
@api_view(["DELETE"])
def delete_user(request , user_id):
    try:
        user = User.objects.get(pk = user_id)
        user.delete()
        return Response({"message":"Delete user successfully"},status=status.HTTP_200_OK)
    except User.DoesNotExist:
        return Response({"Error":"User not found"},status=status.HTTP_400_BAD_REQUEST)
@api_view(["GET"])
def search_user(request):
    query = request.query_params.get("q", "")  # ?q=alice
    ordering = request.query_params.get("ordering", "")
    # if not query:
    #     return Response({"error": "Query parameter 'q' is required."}, status=status.HTTP_400_BAD_REQUEST)
    paginator = UserPagination()
    users = User.objects.filter(
        Q(username__icontains=query) & Q(is_active=True)
    )
    # handle ordering 
    if ordering:
       users = users.order_by(ordering)
           
    # Pagination
       
    page = paginator.paginate_queryset(users, request)
    serializer = UserSerializer(page, many=True)
    total_items = paginator.page.paginator.count
    page_size = paginator.page_size
    total_pages = math.ceil(total_items / page_size)
    return Response({
        "count": total_items,
        "total_pages": total_pages,
        "next": paginator.get_next_link(),
        "previous": paginator.get_previous_link(),
        "results": serializer.data
    },status=status.HTTP_200_OK)
    
   