from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Count
from django.shortcuts import get_object_or_404, redirect, render

from apps.common.decorators import superadmin_required
from apps.organization.forms import AreaForm
from apps.organization.models import Area, Sede


@login_required
@superadmin_required
def area_list_view(request):
    search = request.GET.get("q", "").strip()
    sede_id = request.GET.get("sede", "").strip()
    status = request.GET.get("status", "").strip()
    parent_filter = request.GET.get("parent", "").strip()
    is_default_view = not (search or sede_id or status or parent_filter)

    querystring = request.GET.copy()
    querystring.pop("page", None)

    parent_options = Area.objects.filter(sub_areas__isnull=False).distinct().order_by("name")
    context_extra = {
        "sedes": Sede.objects.order_by("name"),
        "parent_options": parent_options,
        "search": search,
        "selected_sede": sede_id,
        "selected_status": status,
        "selected_parent": parent_filter,
        "status_choices": Area.Status.choices,
        "querystring": querystring.urlencode(),
        "is_default_view": is_default_view,
    }

    if is_default_view:
        top_level = (
            Area.objects.filter(parent__isnull=True)
            .select_related("sede")
            .annotate(children_count=Count("sub_areas", distinct=True))
            .order_by("sede__name", "name")
        )
        paginator = Paginator(top_level, 20)
        page_obj = paginator.get_page(request.GET.get("page"))

        parent_ids = [area.id for area in page_obj]
        children_qs = (
            Area.objects.filter(parent_id__in=parent_ids)
            .select_related("sede", "parent")
            .order_by("parent_id", "name")
        )
        children_by_parent = {}
        for child in children_qs:
            children_by_parent.setdefault(child.parent_id, []).append(child)

        rows = []
        for area in page_obj:
            rows.append({"area": area, "is_child": False, "children_count": area.children_count})
            for child in children_by_parent.get(area.id, []):
                rows.append({"area": child, "is_child": True, "children_count": 0})

        context_extra["page_obj"] = page_obj
        context_extra["rows"] = rows
        return render(request, "organization/area_list.html", context_extra)

    areas = Area.objects.select_related("sede", "parent").annotate(
        children_count=Count("sub_areas", distinct=True)
    )
    if search:
        areas = areas.filter(name__icontains=search)
    if sede_id:
        areas = areas.filter(sede_id=sede_id)
    if status:
        areas = areas.filter(status=status)
    if parent_filter == "root":
        areas = areas.filter(parent__isnull=True)
    elif parent_filter:
        areas = areas.filter(parent_id=parent_filter)
    areas = areas.order_by("sede__name", "name")

    paginator = Paginator(areas, 20)
    page_obj = paginator.get_page(request.GET.get("page"))
    rows = [
        {"area": area, "is_child": bool(area.parent_id), "children_count": area.children_count}
        for area in page_obj
    ]

    context_extra["page_obj"] = page_obj
    context_extra["rows"] = rows
    return render(request, "organization/area_list.html", context_extra)


@login_required
@superadmin_required
def area_create_view(request):
    if request.method == "POST":
        form = AreaForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect("organization:area_list")
    else:
        form = AreaForm()
    return render(request, "organization/area_form.html", {"form": form, "title": "Nueva area"})


@login_required
@superadmin_required
def area_edit_view(request, pk):
    area = get_object_or_404(Area, pk=pk)
    if request.method == "POST":
        form = AreaForm(request.POST, instance=area)
        if form.is_valid():
            form.save()
            return redirect("organization:area_list")
    else:
        form = AreaForm(instance=area)
    return render(request, "organization/area_form.html", {"form": form, "title": "Editar area"})