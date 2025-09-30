from django.shortcuts import render
from .serializer import CheckRecordSerializer,CheckoutItemSerializer
from .models import CheckRecord,CheckoutItem
from rest_framework import viewsets
from rest_framework.response import Response
from rest_framework import status
from rest_framework.decorators import api_view,permission_classes,parser_classes
from rest_framework.permissions import AllowAny
from rest_framework.parsers import MultiPartParser, FormParser
# Export
from openpyxl import Workbook
from django.http import HttpResponse
# pagination
from rest_framework.pagination import PageNumberPagination
import math
from datetime import datetime

# Create your views here.
# we dont need to create the viewset for CheckoutItemSerializer because inside CheckRecordSerializer also have CheckoutItemSerializer 
class CheckRecordViewSet(viewsets.ModelViewSet):
    queryset = CheckRecord.objects.all()
    serializer_class = CheckRecordSerializer
@api_view(["GET"])
@permission_classes([AllowAny])
def get_all_record(request):
    queryset = CheckRecord.objects.all()
    record_serialize = CheckRecordSerializer(queryset,many=True)
    return Response({"record":record_serialize.data} ,status=status.HTTP_200_OK)
# Response just return the json data so it's suitable for returing dict , list 
# HttpResponse Return raw HTTP responses, usually HTML, text, or binary data. Works perfectly for binary files, PDFs, images, Excel, etc.
@api_view(["GET"])
@permission_classes([AllowAny])
def export_checkrecords(request):
    queryset = CheckRecord.objects.all()
    wb = Workbook()
    ws = wb.active
    ws.title = "レコード確認"
    # Add headers (column names)
    headers = [
        "Date", "CheckinTime", "CheckinPerson",
        "CheckoutTime", "CheckoutPerson", "Window", "Blinder",
        "Door", "AirCon", "Light", "Fire"
    ]
    ws.append(headers)
    for record in queryset:
        ws.append([
            record.date_day,
            record.checkin_time,
            record.checkin_person,
            record.checkout_time,
            record.checkout_person,
            record.has_window,
            record.blinder,
            record.door,
            record.air_con,
            record.light,
            record.fire
        ])
        # The MIME type for Microsoft Excel .xlsx files is:
        # application/vnd.openxmlformats-officedocument.spreadsheetml.sheet
        # This MIME means:
        # Open in Excel application
        # Offer to download
        # Don’t try to render as HTML
    response = HttpResponse(
        content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        )
#     Purpose: Tell the browser this is a file attachment, not normal page content.

# "attachment" → forces download rather than inline display.

# filename="checkrecords.xlsx" → suggests a default name for the downloaded file.

# ✅ Example below:

# Without Content-Disposition → browser might try to display raw content.

# With Content-Disposition: attachment → browser shows a download dialog with the given filename.
    response["Content-Disposition"] = 'attachment; filename="checkrecords.xlsx"'
     # Save workbook to response
    wb.save(response)
    return response
class CheckRecordPagination(PageNumberPagination):
    page_size = 3
    page_size_query_param = 'page_size'
@api_view(["GET"])
@permission_classes([AllowAny])
def get_checkrecords_paginated(request):
    queryset = CheckRecord.objects.all().order_by('date_day')
    ordering = request.query_params.get("ordering", "")
    if ordering:
       queryset = queryset.order_by(ordering)
    paginator = CheckRecordPagination()
    page = paginator.paginate_queryset(queryset, request)
    serializer = CheckRecordSerializer(page, many=True)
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
@api_view(["POST"])
@permission_classes([AllowAny])
@parser_classes([MultiPartParser, FormParser])
def add_checkitem_to_record(request, record_id):
    try:
        record = CheckRecord.objects.get(pk=record_id)
    except CheckRecord.DoesNotExist:
        return Response({"error": "CheckRecord not found"}, status=status.HTTP_404_NOT_FOUND)
    # Update any data of record
    record_serializer = CheckRecordSerializer(record,data = request.data,partial=True)
    if record_serializer.is_valid():
        record_serializer.save()
    else:
        return Response(record_serializer.errors, status=status.HTTP_404_NOT_FOUND)
    # because request.data is immutable object so we need to clone it via .copy() method
    # In case of user send the id via body so we dont need to clone the new one but if user send id via URL we need to clone request.data
    # object to add the new attribute to it
    # data = request.data.copy()
    files = request.FILES.getlist("images")  # danh sách file từ frontend
    created_items = []
    for f in files:     
        serializer = CheckoutItemSerializer(data={"record": record.id, "image_url": f})
        if serializer.is_valid():
            serializer.save()
            created_items.append(serializer.data)    
        else:
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    return Response({"message":"checkout successfully","items":created_items}, status=status.HTTP_200_OK)
@api_view(["POST"])
@permission_classes([AllowAny])
@parser_classes([MultiPartParser, FormParser])
def update_multiple_checkout_items(request):
    results = []
    index = 0
    while True:
        item_id = request.data.get(f"update_item[{index}][id]")
        file = request.FILES.get(f"update_item[{index}][image_url]")

        if not item_id:  # stop loop
            break
        try:
            item = CheckoutItem.objects.get(pk=item_id)
        except CheckoutItem.DoesNotExist:
            return Response({"error": f"CheckoutItem {item_id} not found"}, status=404)
        serializer = CheckoutItemSerializer(item, data={"image_url": file}, partial=True)
        if serializer.is_valid():
            serializer.save()
            results.append(serializer.data)
        else:
            return Response(serializer.errors, status=400)

        index += 1

    return Response(results, status=200)
    
@api_view(["GET"])
@permission_classes([AllowAny])
def getCurrentTime(request):
    dateFormat = datetime.now().strftime("%Y-%m-%d")
    query_set = CheckRecord.objects.filter(date_day = dateFormat)
    serialize = CheckRecordSerializer(query_set,many=True)
    return Response(serialize.data,status=status.HTTP_200_OK)
@api_view(["POST"])
def getPickDate(request):
    dateData = request.data.get("date")  # get "date" from request body
    date_filter = CheckRecord.objects.filter(date_day=dateData)
    paginator = CheckRecordPagination()
    page = paginator.paginate_queryset(date_filter, request)
    total_items = paginator.page.paginator.count
    page_size = paginator.page_size
    total_pages = math.ceil(total_items / page_size)
   
    if not dateData:
        return Response({"error": "Date not provided"}, status=status.HTTP_400_BAD_REQUEST)
    if date_filter.exists():
        date_serializer = CheckRecordSerializer(page, many=True)
        return Response({
        "count": total_items,
        "total_pages": total_pages,
        "next": paginator.get_next_link(),
        "previous": paginator.get_previous_link(),
        "results": date_serializer.data
    },status=status.HTTP_200_OK)
    
    return Response( [], status=status.HTTP_200_OK)
    