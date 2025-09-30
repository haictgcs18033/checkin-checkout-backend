from django.urls import include,path
from . import views
urlpatterns = [
    path("get-all-data/",views.get_all_record,name="get-all-record"),
    path("export-checkrecords/",views.export_checkrecords,name = "export_record"),
    path("checkrecords/",views.get_checkrecords_paginated,name = "get_check_record"),
    path("update-check-item/<int:record_id>/",views.add_checkitem_to_record,name = "update_record"),
    path("get-current-day/",views.getCurrentTime,name = "getCurrentTime"),
    path("update-checkout-item/",views.update_multiple_checkout_items,name="update_checkou_item"),
    path("get-pick-date/",views.getPickDate,name="get_pick_date")
] 