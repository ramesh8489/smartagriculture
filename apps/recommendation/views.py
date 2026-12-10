from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import FormView

from .forms import RecommendationForm
from .models import RecommendationRequest
from .ml_service import recommend_crops


class RecommendationView(LoginRequiredMixin, FormView):
    form_class = RecommendationForm
    template_name = "recommendation/form.html"

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["farmer"] = self.request.user
        return kwargs

    def form_valid(self, form):
        soil_type = form.cleaned_data["soil_type"]
        season = form.cleaned_data.get("season")
        rainfall_mm = form.cleaned_data.get("rainfall_mm")
        farm = form.cleaned_data.get("farm")

        results = recommend_crops(soil_type, season, rainfall_mm, top_n=5)

        RecommendationRequest.objects.create(
            farmer=self.request.user, farm=farm, soil_type=soil_type,
            season=season or "", rainfall_mm=rainfall_mm,
            top_result=results[0]["crop"].name if results and results[0]["crop"] else "",
        )

        return self.render_to_response(self.get_context_data(form=form, results=results))
