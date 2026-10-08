from sop_phone.models import PhoneInfo
from netbox.plugins import PluginTemplateExtension
from dcim.models import Site

class SopPhonePluginExtension(PluginTemplateExtension):

    models = ['dcim.site']
    
    def right_page(self):
        object = self.context.get("object")
        if object is None:
            return ''
        if not isinstance(object, Site):
            return ''
        return self.render("sop_phone/inc/cards/phoneinfo_on_site.html", extra_context=self.get_extra_context(object))
    
    # La récupération du contexte crée l'objet PhoneInfo s'il n'existe pas
    def get_extra_context(self, instance:Site) -> dict:
        context = {}
        if not instance:
            raise Http404("No instance given.")
        phone_info:PhoneInfo
        if not PhoneInfo.objects.filter(site=instance).exists():
            phone_info = PhoneInfo.objects.create(site=instance)
            phone_info.full_clean()
            phone_info.snapshot()
            phone_info._changelog_message=f"Creating PhoneInfo for {instance}"
            phone_info.save()
        phone_info=PhoneInfo.objects.get(site=instance)
        context['phone_info'] = phone_info
        context['num_del'] = phone_info.get_del_count()
        context['num_did'] = phone_info.get_did_count()
        return context

template_extensions = list()
template_extensions.append(SopPhonePluginExtension)
