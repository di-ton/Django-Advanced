from urllib.request import Request

from django.contrib.auth.mixins import UserPassesTestMixin, LoginRequiredMixin
from django.http import HttpResponse, HttpRequest
from django.shortcuts import render, redirect
from django.urls import reverse_lazy, reverse
from django.views.generic import CreateView, UpdateView, DetailView, DeleteView

from common.forms import CommentBaseForm
from pets.forms import PetCreateForm, PetEditForm, PetDeleteForm
from pets.models import Pet



class PetAddView(LoginRequiredMixin, CreateView):
    model = Pet
    form_class = PetCreateForm
    success_url = reverse_lazy("profile-details", kwargs={"pk": 1})
    template_name = "pets/pet-add-page.html"

    def form_valid(self, form):
        self.object = form.save(commit=False)
        self.object.user = self.request.user
        self.object.save()
        return super().form_valid(form)



class PetDetailView(DetailView):
    model = Pet
    template_name = "pets/pet-details-page.html"
    slug_url_kwarg = "pet_slug"

    def get_context_data(self, **kwargs):
        kwargs.update({
            "comment_form": CommentBaseForm(),
            "all_photos": self.object.photo_set.prefetch_related("tagged_pets", "like_set").all(),
        })
        return super().get_context_data(**kwargs)


class PetEditView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    model = Pet
    form_class = PetEditForm
    template_name = "pets/pet-edit-page.html"
    slug_url_kwarg = "pet_slug"

    def test_func(self):
        return self.request.user.pk == self.get_object().user.pk


    def get_success_url(self):
        return reverse("pet-details", kwargs={
            "username": self.kwargs.get("username"),
            "pet_slug": self.kwargs.get("pet_slug"),
        })


class PetDeleteView(LoginRequiredMixin, UserPassesTestMixin,DeleteView):
    model = Pet
    template_name = "pets/pet-delete-page.html"
    form_class = PetDeleteForm
    success_url = reverse_lazy("profile-details", kwargs={"pk": 1})
    slug_url_kwarg = "pet_slug"

    def test_func(self):
        return self.request.user.pk == self.get_object().user.pk


    def get_initial(self):
        return self.object.__dict__

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs.update({"data": self.get_initial()})
        return kwargs


# def pet_delete_view(request: HttpRequest, username:str, pet_slug:str) -> HttpResponse:
#     pet=Pet.objects.get(slug=pet_slug)
#     form = PetDeleteForm(instance=pet)
#
#     if request.method == "POST":
#         pet.delete()
#         return redirect('profile-details', pk=1)
#
#     context = {
#         "pet": pet,
#         "form": form,
#     }
#
#     return render(request, "pets/pet-delete-page.html", context)
















