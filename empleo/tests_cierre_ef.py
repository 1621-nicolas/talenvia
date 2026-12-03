"""Cierre EF. Cada método representa un criterio observable del portal."""
from datetime import timedelta

from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from .models import Empresa, OfertaLaboral, Usuario


class CatalogoEF(TestCase):
    @classmethod
    def setUpTestData(cls):
        cuenta = Usuario.objects.create_user(email="catalogo@example.test", rol=Usuario.Rol.EMPRESA)
        empresa = Empresa.objects.create(usuario=cuenta, razon_social="Empresa EF", estado=Empresa.Estado.APROBADA)
        for titulo, ciudad, modalidad, descripcion, requisitos, dias in [
            ("Analista junior", "Trujillo", "REMOTO", "Inventarios", "Excel", 0),
            ("Operador", "Lima", "PRESENCIAL", "Almacén", "Licencia", 5),
            ("Diseñador", "Trujillo", "HIBRIDO", "Diseño", "CAD", 3),
        ]:
            OfertaLaboral.objects.create(empresa=empresa, titulo=titulo, ubicacion=ciudad,
                modalidad=modalidad, descripcion=descripcion, requisitos=requisitos,
                fecha_cierre=timezone.localdate() + timedelta(days=dias))

    def comprobar(self, filtros, esperados):
        respuesta = self.client.get(reverse("ofertas"), filtros)
        self.assertEqual(respuesta.status_code, 200)
        self.assertCountEqual([oferta.titulo for oferta in respuesta.context["pagina"]], esperados)

    def test_cierre_hoy(self):
        self.comprobar({'q': 'Analista junior'}, ['Analista junior'])

    def test_titulo_parcial(self):
        self.comprobar({'q': 'perad'}, ['Operador'])

    def test_descripcion(self):
        self.comprobar({'q': 'Almacén'}, ['Operador'])

    def test_requisitos(self):
        self.comprobar({'q': 'CAD'}, ['Diseñador'])

    def test_ciudad_parcial(self):
        self.comprobar({'ubicacion': 'truji'}, ['Analista junior', 'Diseñador'])

    def test_ciudad_sin_resultados(self):
        self.comprobar({'ubicacion': 'Piura'}, [])

    def test_presencial(self):
        self.comprobar({'modalidad': 'PRESENCIAL'}, ['Operador'])

    def test_hibrido(self):
        self.comprobar({'modalidad': 'HIBRIDO'}, ['Diseñador'])

    def test_remoto(self):
        self.comprobar({'modalidad': 'REMOTO'}, ['Analista junior'])

    def test_interseccion_vacia(self):
        self.comprobar({'ubicacion': 'Lima', 'modalidad': 'REMOTO'}, [])

    def test_espacios(self):
        self.comprobar({'q': '  Operador  '}, ['Operador'])

    def test_filtros_combinados(self):
        self.comprobar({'q': 'Excel', 'ubicacion': 'Trujillo', 'modalidad': 'REMOTO'}, ['Analista junior'])


class AccesoAnonimoEF(TestCase):

    def test_get_panel(self):
        ruta = reverse("panel")
        self.assertRedirects(self.client.get(ruta), f"{reverse('login')}?next={ruta}")

    def test_get_perfil_postulante(self):
        ruta = reverse("perfil_postulante")
        self.assertRedirects(self.client.get(ruta), f"{reverse('login')}?next={ruta}")

    def test_get_perfil_empresa(self):
        ruta = reverse("perfil_empresa")
        self.assertRedirects(self.client.get(ruta), f"{reverse('login')}?next={ruta}")

    def test_get_mis_ofertas(self):
        ruta = reverse("mis_ofertas")
        self.assertRedirects(self.client.get(ruta), f"{reverse('login')}?next={ruta}")

    def test_get_crear_oferta(self):
        ruta = reverse("crear_oferta")
        self.assertRedirects(self.client.get(ruta), f"{reverse('login')}?next={ruta}")

    def test_get_editar_oferta(self):
        ruta = reverse("editar_oferta", args=[1])
        self.assertRedirects(self.client.get(ruta), f"{reverse('login')}?next={ruta}")

    def test_post_cerrar_oferta(self):
        ruta = reverse("cerrar_oferta", args=[1])
        self.assertRedirects(self.client.post(ruta), f"{reverse('login')}?next={ruta}")

    def test_get_candidatos(self):
        ruta = reverse("candidatos", args=[1])
        self.assertRedirects(self.client.get(ruta), f"{reverse('login')}?next={ruta}")

    def test_post_postular(self):
        ruta = reverse("postular", args=[1])
        self.assertRedirects(self.client.post(ruta), f"{reverse('login')}?next={ruta}")

    def test_get_cargar_cv(self):
        ruta = reverse("cargar_cv")
        self.assertRedirects(self.client.get(ruta), f"{reverse('login')}?next={ruta}")

    def test_get_descargar_cv(self):
        ruta = reverse("descargar_cv", args=[1])
        self.assertRedirects(self.client.get(ruta), f"{reverse('login')}?next={ruta}")

    def test_get_mis_postulaciones(self):
        ruta = reverse("mis_postulaciones")
        self.assertRedirects(self.client.get(ruta), f"{reverse('login')}?next={ruta}")

    def test_post_crear_oferta(self):
        ruta = reverse("crear_oferta")
        self.assertRedirects(self.client.post(ruta), f"{reverse('login')}?next={ruta}")
