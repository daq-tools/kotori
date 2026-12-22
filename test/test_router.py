# -*- coding: utf-8 -*-
# (c) 2026 Andreas Motl <andreas@getkotori.org>
import pytest

from kotori.io.router.path import PathRoutingEngine


@pytest.mark.strategy
def test_path_routing_engine_match_with_parameters():
    """
    Verify route matching resolves path parameters through the Pyramid request.
    """
    router = PathRoutingEngine()
    pattern = '/foo/bar/{resource}'
    router.add_route(pattern, pattern)

    result = router.match('GET', '/foo/bar/entity-1')
    assert result['route'].name == pattern
    assert result['match'] == {'resource': 'entity-1'}


@pytest.mark.strategy
def test_path_routing_engine_rejects_unknown_method():
    """
    Verify route matching respects HTTP method predicates.
    """
    router = PathRoutingEngine()
    pattern = '/foo/bar/{resource}'
    router.add_route(pattern, pattern, methods=['POST'])

    assert router.match('GET', '/foo/bar/entity-1') is None
