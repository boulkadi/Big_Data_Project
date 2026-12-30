import io
import json
import os
import time

import requests

ES_URL = os.getenv("ES_HOST", "http://elasticsearch:9200").rstrip("/")
KIBANA_URL = os.getenv("KIBANA_URL", "http://kibana:5601").rstrip("/")
INDEX_NAME = os.getenv("ES_INDEX", "job-offers")
DATA_VIEW_ID = INDEX_NAME
DASHBOARD_ID = "job-offers-dashboard"
HEADERS = {"kbn-xsrf": "true"}


def wait_for_kibana(timeout_s: int = 270) -> None:
    deadline = time.time() + timeout_s
    while time.time() < deadline:
        try:
            r = requests.get(f"{KIBANA_URL}/api/status", timeout=5)
            if r.status_code == 200:
                level = r.json().get("status", {}).get("overall", {}).get("level")
                if level == "available":
                    print("Kibana est disponible.", flush=True)
                    return
        except Exception:
            pass
        time.sleep(3)
    raise SystemExit(f"Kibana indisponible après {timeout_s}s")


def wait_for_index(timeout_s: int = 180) -> None:
    deadline = time.time() + timeout_s
    while time.time() < deadline:
        try:
            r = requests.head(f"{ES_URL}/{INDEX_NAME}", timeout=5)
            if r.status_code == 200:
                print(f"Index Elasticsearch '{INDEX_NAME}' détecté.", flush=True)
                return
        except Exception:
            pass
        time.sleep(3)
    raise SystemExit(f"Index Elasticsearch '{INDEX_NAME}' absent après {timeout_s}s")


def ensure_data_view() -> None:
    payload = {
        "override": True,
        "data_view": {
            "id": DATA_VIEW_ID,
            "title": INDEX_NAME,
            "name": INDEX_NAME,
            "timeFieldName": "processed_at",
        },
    }
    r = requests.post(
        f"{KIBANA_URL}/api/data_views/data_view",
        headers={**HEADERS, "Content-Type": "application/json"},
        json=payload,
        timeout=15,
    )
    print(f"Data View '{DATA_VIEW_ID}': HTTP {r.status_code}", flush=True)
    r.raise_for_status()


def search_source() -> str:
    return json.dumps(
        {
            "query": {"query": "", "language": "kuery"},
            "filter": [],
            "indexRefName": "kibanaSavedObjectMeta.searchSourceJSON.index",
        }
    )


def index_ref() -> list[dict]:
    return [
        {
            "name": "kibanaSavedObjectMeta.searchSourceJSON.index",
            "type": "index-pattern",
            "id": DATA_VIEW_ID,
        }
    ]


def make_vis(vis_id: str, title: str, vis_state: dict) -> dict:
    return {
        "id": vis_id,
        "type": "visualization",
        "attributes": {
            "title": title,
            "visState": json.dumps(vis_state),
            "uiStateJSON": "{}",
            "description": "",
            "kibanaSavedObjectMeta": {
                "searchSourceJSON": search_source(),
            },
        },
        "references": index_ref(),
    }


def build_saved_objects() -> list[dict]:
    vis_total = make_vis(
        "viz-total-offers",
        "Total d'offres indexées",
        {
            "title": "Total d'offres indexées",
            "type": "metric",
            "aggs": [
                {
                    "id": "1",
                    "enabled": True,
                    "type": "count",
                    "params": {"customLabel": "Offres indexées"},
                    "schema": "metric",
                }
            ],
            "params": {
                "addTooltip": True,
                "addLegend": False,
                "type": "metric",
                "metric": {
                    "percentageMode": False,
                    "useRanges": False,
                    "colorSchema": "Green to Red",
                    "metricColorMode": "None",
                    "colorsRange": [{"from": 0, "to": 10000}],
                    "labels": {"show": True},
                    "invertColors": False,
                    "style": {
                        "bgFill": "#000",
                        "bgColor": False,
                        "labelColor": False,
                        "subText": "",
                        "fontSize": 48,
                    },
                },
            },
        },
    )

    vis_domains_kpi = make_vis(
        "viz-domain-count",
        "Domaines couverts",
        {
            "title": "Domaines couverts",
            "type": "metric",
            "aggs": [
                {
                    "id": "1",
                    "enabled": True,
                    "type": "cardinality",
                    "params": {
                        "field": "domaine",
                        "customLabel": "Domaines distincts",
                    },
                    "schema": "metric",
                }
            ],
            "params": {
                "addTooltip": True,
                "addLegend": False,
                "type": "metric",
                "metric": {
                    "percentageMode": False,
                    "useRanges": False,
                    "colorSchema": "Green to Red",
                    "metricColorMode": "None",
                    "colorsRange": [{"from": 0, "to": 10}],
                    "labels": {"show": True},
                    "invertColors": False,
                    "style": {
                        "bgFill": "#000",
                        "bgColor": False,
                        "labelColor": False,
                        "subText": "",
                        "fontSize": 48,
                    },
                },
            },
        },
    )

    vis_sources_kpi = make_vis(
        "viz-source-count",
        "Sources actives",
        {
            "title": "Sources actives",
            "type": "metric",
            "aggs": [
                {
                    "id": "1",
                    "enabled": True,
                    "type": "cardinality",
                    "params": {
                        "field": "source",
                        "customLabel": "Sources distinctes",
                    },
                    "schema": "metric",
                }
            ],
            "params": {
                "addTooltip": True,
                "addLegend": False,
                "type": "metric",
                "metric": {
                    "percentageMode": False,
                    "useRanges": False,
                    "colorSchema": "Green to Red",
                    "metricColorMode": "None",
                    "colorsRange": [{"from": 0, "to": 10}],
                    "labels": {"show": True},
                    "invertColors": False,
                    "style": {
                        "bgFill": "#000",
                        "bgColor": False,
                        "labelColor": False,
                        "subText": "",
                        "fontSize": 48,
                    },
                },
            },
        },
    )

    vis_by_domain = make_vis(
        "viz-by-domain",
        "Nombre d'offres par domaine",
        {
            "title": "Nombre d'offres par domaine",
            "type": "histogram",
            "aggs": [
                {
                    "id": "1",
                    "enabled": True,
                    "type": "count",
                    "params": {"customLabel": "Nombre d'offres"},
                    "schema": "metric",
                },
                {
                    "id": "2",
                    "enabled": True,
                    "type": "terms",
                    "params": {
                        "field": "domaine",
                        "orderBy": "1",
                        "order": "desc",
                        "size": 10,
                        "otherBucket": False,
                        "missingBucket": False,
                        "customLabel": "Domaine",
                    },
                    "schema": "segment",
                },
            ],
            "params": {
                "type": "histogram",
                "grid": {"categoryLines": False},
                "categoryAxes": [
                    {
                        "id": "CategoryAxis-1",
                        "type": "category",
                        "position": "bottom",
                        "show": True,
                        "style": {},
                        "scale": {"type": "linear"},
                        "labels": {"show": True, "filter": True, "truncate": 100},
                        "title": {},
                    }
                ],
                "valueAxes": [
                    {
                        "id": "ValueAxis-1",
                        "name": "LeftAxis-1",
                        "type": "value",
                        "position": "left",
                        "show": True,
                        "style": {},
                        "scale": {"type": "linear", "mode": "normal"},
                        "labels": {"show": True, "rotate": 0, "filter": False, "truncate": 100},
                        "title": {"text": "Nombre d'offres"},
                    }
                ],
                "seriesParams": [
                    {
                        "show": True,
                        "type": "histogram",
                        "mode": "normal",
                        "data": {"label": "Nombre d'offres", "id": "1"},
                        "valueAxis": "ValueAxis-1",
                        "drawLinesBetweenPoints": True,
                        "lineWidth": 2,
                        "showCircles": True,
                    }
                ],
                "addTooltip": True,
                "addLegend": False,
                "legendPosition": "right",
                "times": [],
                "addTimeMarker": False,
                "labels": {"show": True},
                "thresholdLine": {
                    "show": False,
                    "value": 10,
                    "width": 1,
                    "style": "full",
                    "color": "#E7664C",
                },
            },
        },
    )

    vis_by_source = make_vis(
        "viz-by-source",
        "Répartition par source (file / mastodon)",
        {
            "title": "Répartition par source (file / mastodon)",
            "type": "pie",
            "aggs": [
                {
                    "id": "1",
                    "enabled": True,
                    "type": "count",
                    "params": {"customLabel": "Offres"},
                    "schema": "metric",
                },
                {
                    "id": "2",
                    "enabled": True,
                    "type": "terms",
                    "params": {
                        "field": "source",
                        "orderBy": "1",
                        "order": "desc",
                        "size": 10,
                        "otherBucket": False,
                        "missingBucket": False,
                        "customLabel": "Source",
                    },
                    "schema": "segment",
                },
            ],
            "params": {
                "type": "pie",
                "addTooltip": True,
                "addLegend": True,
                "legendPosition": "right",
                "isDonut": True,
                "labels": {
                    "show": True,
                    "values": True,
                    "last_level": True,
                    "truncate": 100,
                },
            },
        },
    )

    vis_over_time = make_vis(
        "viz-over-time",
        "Flux d'offres traitées dans le temps (par domaine)",
        {
            "title": "Flux d'offres traitées dans le temps (par domaine)",
            "type": "histogram",
            "aggs": [
                {
                    "id": "1",
                    "enabled": True,
                    "type": "count",
                    "params": {"customLabel": "Offres / intervalle"},
                    "schema": "metric",
                },
                {
                    "id": "2",
                    "enabled": True,
                    "type": "date_histogram",
                    "params": {
                        "field": "processed_at",
                        "timeRange": {"from": "now-1h", "to": "now"},
                        "useNormalizedEsInterval": True,
                        "scaleMetricValues": False,
                        "interval": "auto",
                        "drop_partials": False,
                        "min_doc_count": 1,
                        "extended_bounds": {},
                        "customLabel": "Date de traitement (processed_at)",
                    },
                    "schema": "segment",
                },
                {
                    "id": "3",
                    "enabled": True,
                    "type": "terms",
                    "params": {
                        "field": "domaine",
                        "orderBy": "1",
                        "order": "desc",
                        "size": 10,
                        "otherBucket": False,
                        "missingBucket": False,
                        "customLabel": "Domaine",
                    },
                    "schema": "group",
                },
            ],
            "params": {
                "type": "histogram",
                "grid": {"categoryLines": False},
                "categoryAxes": [
                    {
                        "id": "CategoryAxis-1",
                        "type": "category",
                        "position": "bottom",
                        "show": True,
                        "style": {},
                        "scale": {"type": "linear"},
                        "labels": {"show": True, "filter": True, "truncate": 100},
                        "title": {},
                    }
                ],
                "valueAxes": [
                    {
                        "id": "ValueAxis-1",
                        "name": "LeftAxis-1",
                        "type": "value",
                        "position": "left",
                        "show": True,
                        "style": {},
                        "scale": {"type": "linear", "mode": "normal"},
                        "labels": {"show": True, "rotate": 0, "filter": False, "truncate": 100},
                        "title": {"text": "Offres"},
                    }
                ],
                "seriesParams": [
                    {
                        "show": True,
                        "type": "histogram",
                        "mode": "stacked",
                        "data": {"label": "Offres / intervalle", "id": "1"},
                        "valueAxis": "ValueAxis-1",
                        "drawLinesBetweenPoints": True,
                        "lineWidth": 2,
                        "showCircles": True,
                    }
                ],
                "addTooltip": True,
                "addLegend": True,
                "legendPosition": "right",
                "times": [],
                "addTimeMarker": False,
                "labels": {"show": False},
                "thresholdLine": {
                    "show": False,
                    "value": 10,
                    "width": 1,
                    "style": "full",
                    "color": "#E7664C",
                },
            },
        },
    )

    vis_table = make_vis(
        "viz-domain-source-table",
        "Tableau : Domaine × Source",
        {
            "title": "Tableau : Domaine × Source",
            "type": "table",
            "aggs": [
                {
                    "id": "1",
                    "enabled": True,
                    "type": "count",
                    "params": {"customLabel": "Offres"},
                    "schema": "metric",
                },
                {
                    "id": "2",
                    "enabled": True,
                    "type": "terms",
                    "params": {
                        "field": "domaine",
                        "orderBy": "1",
                        "order": "desc",
                        "size": 10,
                        "otherBucket": False,
                        "missingBucket": False,
                        "customLabel": "Domaine",
                    },
                    "schema": "bucket",
                },
                {
                    "id": "3",
                    "enabled": True,
                    "type": "terms",
                    "params": {
                        "field": "source",
                        "orderBy": "1",
                        "order": "desc",
                        "size": 10,
                        "otherBucket": False,
                        "missingBucket": False,
                        "customLabel": "Source",
                    },
                    "schema": "bucket",
                },
            ],
            "params": {
                "perPage": 10,
                "showPartialRows": False,
                "showMetricsAtAllLevels": False,
                "showTotal": True,
                "totalFunc": "sum",
                "percentageCol": "",
                "row": True,
            },
        },
    )

    saved_search = {
        "id": "job-offers-recent",
        "type": "search",
        "attributes": {
            "title": "Dernières offres classées",
            "description": "Flux temps réel des offres indexées par Spark MLlib",
            "columns": ["domaine", "source", "text"],
            "sort": [["processed_at", "desc"]],
            "grid": {},
            "hideChart": False,
            "kibanaSavedObjectMeta": {
                "searchSourceJSON": search_source(),
            },
        },
        "references": index_ref(),
    }

    panels_spec = [
        ("panel_1", "visualization", "viz-total-offers", 0, 0, 16, 6),
        ("panel_2", "visualization", "viz-domain-count", 16, 0, 16, 6),
        ("panel_3", "visualization", "viz-source-count", 32, 0, 16, 6),
        ("panel_4", "visualization", "viz-by-domain", 0, 6, 28, 14),
        ("panel_5", "visualization", "viz-by-source", 28, 6, 20, 14),
        ("panel_6", "visualization", "viz-over-time", 0, 20, 48, 14),
        ("panel_7", "visualization", "viz-domain-source-table", 0, 34, 18, 14),
        ("panel_8", "search", "job-offers-recent", 18, 34, 30, 14),
    ]

    panels_json = []
    dashboard_refs = []
    for i, (ref_name, obj_type, obj_id, x, y, w, h) in enumerate(panels_spec, start=1):
        panels_json.append(
            {
                "version": "8.13.0",
                "type": obj_type,
                "gridData": {"x": x, "y": y, "w": w, "h": h, "i": str(i)},
                "panelIndex": str(i),
                "embeddableConfig": {"enhancements": {}},
                "panelRefName": ref_name,
            }
        )
        dashboard_refs.append(
            {
                "name": ref_name,
                "type": obj_type,
                "id": obj_id,
            }
        )

    dashboard = {
        "id": DASHBOARD_ID,
        "type": "dashboard",
        "attributes": {
            "title": "Offres d'emploi — Temps réel",
            "description": "Classification Big Data (Kafka -> Spark Streaming -> MLlib -> Elasticsearch -> Kibana)",
            "panelsJSON": json.dumps(panels_json),
            "optionsJSON": json.dumps(
                {
                    "useMargins": True,
                    "syncColors": False,
                    "syncCursor": True,
                    "syncTooltips": False,
                    "hidePanelTitles": False,
                }
            ),
            "timeRestore": True,
            "timeFrom": "now-1h",
            "timeTo": "now",
            "refreshInterval": {"pause": False, "value": 5000},
            "kibanaSavedObjectMeta": {
                "searchSourceJSON": json.dumps(
                    {"query": {"query": "", "language": "kuery"}, "filter": []}
                )
            },
        },
        "references": dashboard_refs,
    }

    return [
        vis_total,
        vis_domains_kpi,
        vis_sources_kpi,
        vis_by_domain,
        vis_by_source,
        vis_over_time,
        vis_table,
        saved_search,
        dashboard,
    ]


def import_saved_objects(objects: list[dict]) -> None:
    ndjson = "\n".join(json.dumps(obj) for obj in objects) + "\n"
    files = {"file": ("dashboard.ndjson", io.BytesIO(ndjson.encode("utf-8")), "application/x-ndjson")}
    r = requests.post(
        f"{KIBANA_URL}/api/saved_objects/_import?overwrite=true",
        headers=HEADERS,
        files=files,
        timeout=30,
    )
    print(f"Import saved objects: HTTP {r.status_code} -> {r.text}", flush=True)
    r.raise_for_status()
    result = r.json()
    if not result.get("success", False):
        raise SystemExit(f"Échec import Kibana : {result}")


def set_default_route() -> None:
    r = requests.post(
        f"{KIBANA_URL}/api/kibana/settings",
        headers={**HEADERS, "Content-Type": "application/json"},
        json={"changes": {"defaultRoute": f"/app/dashboards#/view/{DASHBOARD_ID}"}},
        timeout=15,
    )
    print(f"Default route Kibana: HTTP {r.status_code} -> {r.text}", flush=True)


def main() -> None:
    wait_for_kibana()
    wait_for_index()
    ensure_data_view()
    import_saved_objects(build_saved_objects())
    set_default_route()
    print(
        f"Dashboard prêt : {KIBANA_URL}/app/dashboards#/view/{DASHBOARD_ID}",
        flush=True,
    )


if __name__ == "__main__":
    main()
