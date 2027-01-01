# -*- coding: utf-8 -*-
# (c) 2027 Andreas Motl <andreas@getkotori.org>
import kotori
from cornice import Service
from pyramid.config import Configurator
from webob import Request


def test_basic_kotori_pyramid_cornice_usage():
    """
    Verify basic Kotori, Pyramid, and Cornice usage works.

    Pyramid and Cornice still require ``pkg_resources``, which is removed in
    setuptools 82. Exercising both frameworks here makes sure dependency
    resolution doesn't silently select an incompatible setuptools release.
    """
    assert kotori.APP_NAME.startswith("Kotori")

    service = Service(name="example", path="/example")

    @service.get()
    def example_get(request):
        return {"status": "ok"}

    config = Configurator()
    config.include("cornice")
    config.add_cornice_service(service)
    app = config.make_wsgi_app()

    response = Request.blank("/example").get_response(app)
    assert response.status_int == 200
    assert response.json == {"status": "ok"}
