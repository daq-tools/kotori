"""Redirects for documentation pages that moved.

The keys are Sphinx docnames relative to ``doc/source/``. The values are
absolute site paths; ``sphinx-reredirects`` turns them into paths relative to
each redirect page. Keep one entry per moved page so old URLs keep working.
"""

redirects = {
    # about
    "about/scenarios": "/about/scenario.html",
    "about/technologies": "/about/technology.html",

    # clients
    "clients/arduino-esp8266": "/client/arduino-esp8266.html",
    "clients/bash": "/client/bash.html",
    "clients/homie": "/client/homie.html",
    "clients/http": "/client/http.html",
    "clients/index": "/client/index.html",
    "clients/javascript": "/client/javascript.html",
    "clients/lua-nodemcu": "/client/lua-nodemcu.html",
    "clients/micropython": "/client/micropython.html",
    "clients/mqtt": "/client/mqtt.html",
    "clients/php": "/client/php.html",
    "clients/python": "/client/python.html",

    # development
    "development/ideas": "/development/idea.html",
    "development/notepad/links": "/development/notepad/link.html",
    "development/research/applications/environmental-monitoring": (
        "/development/research/application/environmental-monitoring.html"
    ),
    "development/research/applications/monitoring-systems": (
        "/development/research/application/monitoring-system.html"
    ),
    "development/research/components/audio": (
        "/development/research/component/audio.html"
    ),
    "development/research/components/bus-systems": (
        "/development/research/component/bus-system.html"
    ),
    "development/research/components/databases": (
        "/development/research/component/database.html"
    ),
    "development/research/components/decoders": (
        "/development/research/component/decoder.html"
    ),
    "development/research/components/devices": (
        "/development/research/component/device.html"
    ),
    "development/research/components/protocols": (
        "/development/research/component/protocol.html"
    ),
    "development/research/components/radios": (
        "/development/research/component/radio.html"
    ),
    "development/research/components/ui": "/development/research/component/ui.html",
    "development/research/components/watchdogs": (
        "/development/research/component/watchdog.html"
    ),
    "development/research/prior-art/adapters": (
        "/development/research/prior-art/adapter.html"
    ),
    "development/research/prior-art/platforms": (
        "/development/research/prior-art/platform.html"
    ),
    "development/research/prior-art/products": (
        "/development/research/prior-art/product.html"
    ),
    "development/research/science/links": "/development/research/science/link.html",
    "development/tests": "/development/test.html",

    # faq
    "faq/processing-tags": "/faq/processing-tag.html",

    # getting-started
    "getting-started/basic-http": "/start/basic-http.html",
    "getting-started/basic-mqtt": "/start/basic-mqtt.html",
    "getting-started/index": "/start/index.html",
    "getting-started/sawtooth": "/start/sawtooth.html",
    "getting-started/troubleshooting": "/start/troubleshooting.html",

    # handbook
    "handbook/acquisition/events": "/handbook/acquisition/event.html",
    "handbook/forwarders/http-api-acquire": "/handbook/forwarder/http-api-acquire.html",
    "handbook/forwarders/http-api-export": "/handbook/forwarder/http-api-export.html",
    "handbook/forwarders/index": "/handbook/forwarder/index.html",

    # project
    "project/changes": "/project/changelog.html",

    # setup
    "setup/docker": "/install/docker.html",
    "setup/index": "/install/index.html",
    "setup/linux-arch": "/install/linux-arch.html",
    "setup/linux-debian": "/install/linux-debian.html",
    "setup/macos": "/install/macos.html",
    "setup/nginx": "/install/nginx.html",
    "setup/python-package": "/install/python-package.html",
    "setup/rabbitmq": "/install/rabbitmq.html",
    "setup/sandbox": "/development/sandbox.html",
    "setup/security": "/install/security.html",
    "setup/troubleshooting": "/install/troubleshooting.html",
}
