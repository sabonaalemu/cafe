from django.urls import path

from . import views as v

urlpatterns = [
    path("inventory/", v.IngredientList.as_view(), name="ingredient_list"),
    path("inventory/add/", v.IngredientCreate.as_view(), name="ingredient_add"),
    path("inventory/<int:pk>/edit/", v.IngredientUpdate.as_view(), name="ingredient_edit"),
    path("inventory/<int:pk>/delete/", v.IngredientDelete.as_view(), name="ingredient_delete"),
    path("suppliers/", v.SupplierList.as_view(), name="supplier_list"),
    path("suppliers/add/", v.SupplierCreate.as_view(), name="supplier_add"),
    path("suppliers/<int:pk>/edit/", v.SupplierUpdate.as_view(), name="supplier_edit"),
    path("suppliers/<int:pk>/delete/", v.SupplierDelete.as_view(), name="supplier_delete"),
    path("stock/", v.StockList.as_view(), name="stock_list"),
    path("stock/add/", v.StockCreate.as_view(), name="stock_add"),
    path("recipes/", v.RecipeList.as_view(), name="recipe_list"),
    path("recipes/add/", v.RecipeCreate.as_view(), name="recipe_add"),
    path("recipes/<int:pk>/edit/", v.RecipeUpdate.as_view(), name="recipe_edit"),
    path("recipes/<int:pk>/delete/", v.RecipeDelete.as_view(), name="recipe_delete"),
]
