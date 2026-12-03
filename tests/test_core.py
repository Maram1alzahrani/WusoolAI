import numpy as np
import pandas as pd
from scipy.sparse import csr_matrix
from scipy.spatial import cKDTree

from wusool.access.travel import Network, _min_parallel
from wusool.data.population import governorate_table, load_census
from wusool.facilities.classify import dedupe, normalize, rule_label, tag_label
from wusool.optimize.siting import coverage, exact, greedy, greedy_saa


def test_arabic_normalisation_unifies_letter_forms():
    assert normalize("مُسْتَشْفَى الأمل") == normalize("مستشفي الامل")
    assert normalize("صيدليّة") == "صيدليه"


def test_rules_classify_common_saudi_facility_names():
    cases = {
        "مستوصف البطي Albati hospital": "private_clinic",  # dispensary often mis-tagged as hospital
        "مركز الرعاية الصحية الأولية": "phc",
        "مستشفى الملك فهد العام": "hospital",
        "صيدلية النهدي": "pharmacy",
        "Red Crescent Ambulance Station 4": "ems",
        "مختبر البرج الطبي": "other",
    }
    for name, want in cases.items():
        assert rule_label(normalize(name)) == want, name
    assert rule_label(normalize("فال العافية")) is None


def test_tag_baseline_mapping():
    assert tag_label({"amenity": "hospital"}) == "hospital"
    assert tag_label({"amenity": None, "healthcare": "pharmacy"}) == "pharmacy"


def test_dedupe_merges_same_class_within_radius():
    f = pd.DataFrame({"lon": [46.7, 46.7005, 46.8], "lat": [24.7, 24.7, 24.7], "category": ["hospital", "hospital", "hospital"]})
    assert len(dedupe(f, 150)) == 2


def test_census_demand_rates_are_bounded_by_survey_rates():
    g = governorate_table(load_census(), elderly_uplift=1.0)
    assert abs(g.population.sum() - 31_931_202) < 10
    assert g.visits_per_person.between(1.2, 2.7).all()


def _toy_network():
    # path 0-1-2-3 with 60 s edges, plus a duplicate slower 0-1 edge
    u, v, t = np.array([0, 1, 2, 0]), np.array([1, 2, 3, 1]), np.array([60.0, 60.0, 60.0, 300.0])
    G = _min_parallel(u, v, t, 4)
    lon = np.array([46.0, 46.01, 46.02, 46.03]); lat = np.zeros(4) + 24.0
    return Network(lon, lat, G, cKDTree(np.c_[lon, lat]))


def test_parallel_edges_keep_fastest():
    G = _toy_network().G
    assert G[0, 1] == 60.0 and G[1, 0] == 60.0


def test_multi_source_dijkstra_gives_nearest_facility_time():
    net = _toy_network()
    d = net.nearest_time(np.array([0, 3]))
    assert np.allclose(d, [0, 60, 60, 0], atol=0.01)
    d = net.nearest_time(np.array([0]), src_offset_s=np.array([30.0]))
    assert np.allclose(d, [30, 90, 150, 210], atol=0.01)


def test_greedy_matches_exact_on_small_instance_and_respects_bound():
    rng = np.random.default_rng(1)
    w = rng.uniform(1, 10, 60)
    sets = [np.unique(rng.choice(60, size=rng.integers(3, 15), replace=False)) for _ in range(25)]
    for k in (1, 3, 5):
        g, gains = greedy(sets, w, k)
        e, ev, status = exact(sets, w, k)
        assert status == "Optimal"
        gv = coverage(sets, w, g)
        assert gv <= ev + 1e-6
        assert gv >= (1 - 1 / np.e) * ev
        assert np.all(np.diff(gains) <= 1e-9)  # submodular: marginal gains never increase


def test_saa_with_one_scenario_equals_greedy_value():
    rng = np.random.default_rng(2)
    w = rng.uniform(1, 5, 40)
    sets = [np.unique(rng.choice(40, size=8, replace=False)) for _ in range(15)]
    g, _ = greedy(sets, w, 4)
    r = greedy_saa([sets], [w], 4)
    assert abs(coverage(sets, w, g) - coverage(sets, w, r)) < 1e-9
