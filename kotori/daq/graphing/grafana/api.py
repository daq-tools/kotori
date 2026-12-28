# -*- coding: utf-8 -*-
# (c) 2015-2021 Andreas Motl, <andreas@getkotori.org>
from copy import deepcopy
from twisted.logger import Logger
from grafana_api_client import GrafanaClient, GrafanaServerError, GrafanaPreconditionFailedError, GrafanaClientError

log = Logger()


def redact_datasource_data(data):
    """
    Return a copy of a datasource payload with credentials redacted for logging.
    """
    redacted = deepcopy(data or {})
    for key in list(redacted):
        if "password" in key.lower():
            redacted[key] = "***"
        elif key == "secureJsonData" and isinstance(redacted[key], dict):
            redacted[key] = {secret_key: "***" for secret_key in redacted[key]}
    return redacted


class GrafanaApi(object):
    """
    A small wrapper around ``grafana_api_client``.
    https://pypi.python.org/pypi/grafana_api_client
    """

    def __init__(self, host='localhost', port=3000, username='admin', password='admin'):
        self.host = host
        self.port = port
        self.username = username
        self.password = password

        # A GrafanaClient instance
        self.grafana_client = None

        # The uid of the "Instant Dashboards" folder
        self.instant_folder_uid = u'instagraf'
        self.instant_folder_title = u'# Instant Dashboards'

        self.connect()

    def connect(self):
        self.grafana_client = GrafanaClient((self.username, self.password), host=self.host, port=self.port)
        try:
            self.ensure_instant_folder()
        except Exception as ex:
            log.warn(u'Problem creating instant folder: {ex}', ex=ex)

    def ensure_instant_folder(self):
        return self.ensure_folder(uid=self.instant_folder_uid, title=self.instant_folder_title)

    def ensure_folder(self, uid=None, title=None):

        try:
            return self.get_folder(uid=uid)

        except GrafanaClientError as ex:
            message = str(ex)
            if '404' in message or 'not-found' in message or 'Folder not found' in message:
                log.debug(u'Folder with uid="{uid}" not found, creating', uid=uid)
                try:
                    return self.create_folder(uid=uid, title=title)

                except Exception as ex:
                    log.warn(u'Problem creating folder uid="{uid}", title="{title}": {ex}', uid=uid, title=title, ex=ex)

            else:
                log.warn(u'Problem getting folder uid="{uid}"": {ex}', uid=uid, ex=ex)
                raise

    def create_folder(self, uid=None, title=None):
        log.info(u'Creating folder with uid="{uid}" and title="{title}"', uid=uid, title=title)
        data = {}
        if uid: data['uid'] = uid
        if title: data['title'] = title
        try:
            return self.grafana_client.folders.create(**data)

        except GrafanaPreconditionFailedError as ex:
            message = str(ex)
            # Ignore modifications from other users while doing our own
            # TODO: Add some locking mechanisms to protect against these issues
            if 'version-mismatch' in message or 'The folder has been changed by someone else' in message:
                #log.warn('{message}', message=message)
                pass
            else:
                raise

    def get_folder(self, uid):
        log.info('Get folder with uid="{}"'.format(uid))
        data = self.grafana_client.folders[uid].get()
        return data

    def create_datasource(self, name=None, data=None):
        data = data or {}
        data.setdefault('name', name)
        data.setdefault('access', 'proxy')

        name = data['name']

        # TODO: can delete by datasource "id" only. have to inquire using "GET /api/datasources" first
        """
        try:
            log.info('Deleting datasource: {name}', name=name)
            response = self.grafana_client.datasources[name].delete()
            print response
        except GrafanaClientError as ex:
            message = str(ex)
            if '404' in message or 'Dashboard not found' in message:
                log.warn("{message}", message=message)
            else:
                raise
        """

        try:
            log.info('Checking/creating datasource "{name}" with "{data}"', name=name, data=redact_datasource_data(data))
            response = self.grafana_client.datasources.create(**data)
            log.info('Grafana response: {response}', response=response)
        except GrafanaServerError as ex:
            message = str(ex)
            if 'Failed to add datasource' in message:
                log.error("{message}", message=message)
            else:
                raise
        except GrafanaClientError as ex:
            message = str(ex)
            if 'Data source with same name already exists' in message or \
               'data source with the same name already exists' in message.lower():
                log.info("{message}", message=message)
                return self.update_datasource(name, data)
            else:
                raise

        #print grafana.datasources()

    def update_datasource(self, name, data):
        """
        Reconcile an existing datasource with the requested configuration.
        """
        datasources = self.grafana_client.datasources.get()
        existing = next((item for item in datasources if item.get('name') == name), None)
        if existing is None or not existing.get('uid'):
            log.warn('Unable to find existing datasource "{name}" for update', name=name)
            return

        payload = {
            'id': existing.get('id'),
            'uid': existing.get('uid'),
            'orgId': existing.get('orgId'),
            'name': name,
            'type': data.get('type', existing.get('type')),
            'access': data.get('access', existing.get('access', 'proxy')),
            'url': data.get('url', existing.get('url')),
            'user': data.get('user', ''),
            'database': data.get('database', ''),
            'basicAuth': data.get('basicAuth', existing.get('basicAuth', False)),
            'basicAuthUser': data.get('basicAuthUser', existing.get('basicAuthUser', '')),
            'withCredentials': data.get('withCredentials', existing.get('withCredentials', False)),
            'isDefault': data.get('isDefault', existing.get('isDefault', False)),
            'jsonData': data.get('jsonData', existing.get('jsonData', {})),
            'secureJsonData': data.get('secureJsonData', {}),
        }
        payload.update({key: value for key, value in data.items() if key not in payload})

        log.info(
            'Updating datasource "{name}" with "{data}"',
            name=name,
            data=redact_datasource_data(payload),
        )
        endpoint = f"datasources/uid/{existing['uid']}"
        try:
            response = self.grafana_client.make_raw_request("put", endpoint, payload)
        except GrafanaClientError as ex:
            # Grafana 7.x does not provide the UID-based update endpoint.
            if '404' not in str(ex) or not existing.get('id'):
                raise
            response = self.grafana_client.make_raw_request(
                "put", f"datasources/{existing['id']}", payload
            )
        log.info('Grafana response: {response}', response=response)
        return response

    def create_dashboard(self, dashboard, name=None, delete=False):

        if not name:
            name = dashboard.get_title()

        name = self.format_dashboard_name(name)
        uid = name

        # Optionally, delete dashboard upfront.
        if delete:
            try:
                log.info(u'Deleting dashboard "{}"'.format(name))
                response = self.grafana_client.dashboards.uid[uid].delete()
                log.info(u'Grafana response: {response}', response=response)

            except GrafanaClientError as ex:
                message = str(ex)
                if '404' in message or 'Dashboard not found' in message:
                    log.warn(u'{message}', message=message)
                else:
                    raise

        # Create or update dashboard.
        try:
            log.info(u'Creating/updating dashboard "{}"'.format(name))
            dashboard_payload = dashboard.wrap_api()
            response = self.grafana_client.dashboards.db.create(**dashboard_payload)
            log.info(u'Grafana response: {response}', response=response)

        except GrafanaPreconditionFailedError as ex:
            message = str(ex)
            if 'name-exists' in message or 'A dashboard with the same name already exists' in message:
                log.warn(u'{message}', message=message)
            else:
                raise

        # Sanity check: Dashboard should exist now.
        try:
            log.info(u'Checking dashboard "{}"'.format(name))
            self.grafana_client.dashboards.uid[uid].get()
        except GrafanaClientError as ex:
            message = str(ex)
            if '404' in message or 'Dashboard not found' in message:
                log.error(u'Grafana dashboard not found: {message}', message=message)
            else:
                raise

    def get_dashboard(self, name_or_uid):
        try:
            name_or_uid = self.format_dashboard_name(name_or_uid)
            log.info(u'Getting dashboard "{}"'.format(name_or_uid))
            dashboard = self.get_dashboard_by_uid(uid=name_or_uid)
            return dashboard['dashboard']
        except GrafanaClientError as ex:
            message = str(ex)
            if '404' in message or 'Dashboard not found' in message:
                log.info(u'Grafana dashboard not found: {message}', message=message)
            else:
                raise

    def get_dashboard_by_uid(self, uid):
        """
        Will return the dashboard given the dashboard unique identifier (uid).
        http://docs.grafana.org/http_api/dashboard/#get-dashboard-by-uid

        :param uid: Unique dashboard identifier (uid)
        :return:    Dashboard data structure as dictionary
        """
        return self.grafana_client.dashboards.uid[uid].get()

    def format_dashboard_name(self, name):
        return name.replace(' ', '-')

    def demo(self):
        print(grafana.org())
        #    {"id":1,"name":"Main Org."}
        #client.org.replace(name="Your Org Ltd.")
        #    {"id":1,"name":"Your Org Ltd."}

    def get_dashboards(self):
        return self.grafana_client.search(type='dash-db')
