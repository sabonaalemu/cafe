"""Reusable list / create / update / delete views used by every module."""
from django.contrib import messages
from django.db.models import ProtectedError, Q
from django.shortcuts import redirect
from django.urls import reverse
from django.views.generic import CreateView, DeleteView, ListView, UpdateView

from .permissions import RoleRequiredMixin


class ListBase(RoleRequiredMixin, ListView):
    template_name = "crud/list.html"
    paginate_by = 15
    title = ""
    columns = ()  # (heading, attribute name or function(obj))
    search_fields = ()
    add_url = edit_url = delete_url = None
    write_roles = None  # roles allowed to see add/edit/delete buttons

    def get_queryset(self):
        qs = super().get_queryset()
        term = self.request.GET.get("q", "").strip()
        if term and self.search_fields:
            query = Q()
            for field in self.search_fields:
                query |= Q(**{f"{field}__icontains": term})
            qs = qs.filter(query)
        return qs

    def cell(self, obj, spec):
        if callable(spec):
            value = spec(obj)
        elif hasattr(obj, f"get_{spec}_display"):
            value = getattr(obj, f"get_{spec}_display")()
        else:
            value = getattr(obj, spec)
        if isinstance(value, bool):
            return "Yes" if value else "No"
        return "—" if value is None or value == "" else value

    def row_links(self, obj):
        return []

    def get_context_data(self, **kwargs):
        from .permissions import has_role

        context = super().get_context_data(**kwargs)
        can_write = has_role(self.request.user, self.write_roles or self.roles)
        rows = []
        for obj in context["object_list"]:
            rows.append({
                "cells": [self.cell(obj, spec) for _, spec in self.columns],
                "links": self.row_links(obj),
                "edit": reverse(self.edit_url, args=[obj.pk]) if can_write and self.edit_url else None,
                "delete": reverse(self.delete_url, args=[obj.pk]) if can_write and self.delete_url else None,
            })
        context.update(
            title=self.title,
            headings=[heading for heading, _ in self.columns],
            rows=rows,
            add_link=reverse(self.add_url) if can_write and self.add_url else None,
            searchable=bool(self.search_fields),
            q=self.request.GET.get("q", ""),
        )
        return context


class FormViewMixin(RoleRequiredMixin):
    template_name = "crud/form.html"
    title = ""

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["title"] = self.title
        return context

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, "Saved successfully.")
        return response


class CreateBase(FormViewMixin, CreateView):
    pass


class UpdateBase(FormViewMixin, UpdateView):
    pass


class DeleteBase(RoleRequiredMixin, DeleteView):
    template_name = "crud/confirm_delete.html"

    def form_valid(self, form):
        try:
            self.object.delete()
        except ProtectedError:
            messages.error(self.request, "This record is used elsewhere and cannot be deleted.")
        else:
            messages.success(self.request, "Deleted.")
        return redirect(self.get_success_url())
