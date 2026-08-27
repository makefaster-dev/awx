from django.urls import re_path
from django.utils.decorators import method_decorator
from django.utils.translation import gettext_lazy as _
from django.views.decorators.cache import cache_control
from django.views.generic.base import TemplateView

# Shared code for the AWX platform
from awx_plugins.interfaces._temporary_private_licensing_api import detect_server_product_name


# A short, private freshness window lets repeat visits within a minute reuse
# the cached SPA shell instead of re-rendering and re-downloading it, while
# still picking up new UI builds quickly.
@method_decorator(cache_control(private=True, max_age=60), name='dispatch')
class IndexView(TemplateView):
    template_name = 'index_awx.html'

    def get(self, request, *args, **kwargs):
        response = super().get(request, *args, **kwargs)
        # The UI only requests its translation catalog after the app bundle
        # has downloaded and executed, putting it late on the first-paint
        # critical path. Announce it from the document response so the
        # browser fetches it in parallel with the bundle.
        lang = (getattr(request, 'LANGUAGE_CODE', None) or 'en').split('-')[0].lower()
        response['Link'] = f'</locales/{lang}/translation.json>; rel=preload; as=fetch'
        return response


class MigrationsNotran(TemplateView):
    template_name = 'installing.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        product_name = detect_server_product_name()
        context['title'] = _('%s Upgrading' % product_name)
        context['image_alt'] = _('Logo')
        context['aria_spinner'] = _('Loading')
        context['message_upgrade'] = _('%s is currently upgrading.' % product_name)
        context['message_refresh'] = _('This page will refresh when complete.')
        return context


app_name = 'ui'

urlpatterns = [re_path(r'^$', IndexView.as_view(), name='index'), re_path(r'^migrations_notran/$', MigrationsNotran.as_view(), name='migrations_notran')]
