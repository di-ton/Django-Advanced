from copy import copy
from urllib.request import Request

from django.contrib.admin.templatetags.admin_list import search_form
from django.http import HttpResponse
from django.shortcuts import render, redirect, resolve_url
from django.views.generic import TemplateView, ListView

from common.forms import CommentBaseForm, SearchForm
from common.models import Like
from photos.models import Photo



class HomePageView(ListView):
    model = Photo
    template_name = "common/home-page.html"
    context_object_name = "all_photos"
    paginate_by = 3

    def get_context_data(self, *, object_list=None, **kwargs):
        kwargs.update({
            "comment_form": CommentBaseForm(),
            "search_form": SearchForm(),
        })
        return super().get_context_data(object_list=object_list, **kwargs)

    def get_queryset(self):
        queryset = super().get_queryset()
        pet_name = self.request.GET.get("text")

        if pet_name:
            queryset = (queryset.prefetch_related("tagged_pets", "like_set").filter(
                tagged_pets__name__icontains=pet_name
            ))
        return queryset


def like(request, photo_id: int):
    # photo = Photo.objects.get(pk=photo_id)
    like_object = Like.objects.filter(to_photo_id=photo_id, user=request.user).first()

    if like_object:
        like_object.delete()
    else:
        Like.objects.create(to_photo_id=photo_id, user=request.user)

    return redirect(request.META.get('HTTP_REFERER') + f"#{photo_id}")


def share(request, photo_id: int):
    copy(request.META.get('HTTP_HOST') + resolve_url("photo_details", photo_id))

    return redirect(request.META.get('HTTP_REFERER') + f"#{photo_id}")


def add_comment(request, photo_id: int):
    comment_form = CommentBaseForm(request.POST or None)

    if request.method == "POST" and comment_form.is_valid():
        comment = comment_form.save(commit=False)
        comment.to_photo = Photo.objects.get(pk=photo_id)
        comment.user = request.user
        comment.save()
        return redirect(request.META.get('HTTP_REFERER') + f"#{photo_id}")


















