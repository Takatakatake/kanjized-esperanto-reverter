"""Verify exact dictionary rows and their restoration aliases between snapshots."""


from tools.build_reverter_dictionary_from_all_json import to_unicode_esperanto_root


def rows_outside_verified_changes(oldrows, newrows, cases, date, archived=None):
    roots = {root for root, _, _, _ in cases}
    # The tango noun is an independent, unchanged second row for tang.
    if "tang" in roots:
        def tango(row):
            return row['source_root'] == 'tang' and row['kanji'] == '舞ᵀ'
        unchanged = list(filter(tango, oldrows))
        assert len(unchanged) == 1 and list(filter(tango, newrows)) == unchanged
        oldrows = [r for r in oldrows if not tango(r)]
        newrows = [r for r in newrows if not tango(r)]
    moved = set()
    if "tetra" in roots:
        # The number prefix tetra- is outside the revised bird sense.
        def number(row):
            return row["source_root"] == "tetra" and row["kanji"] == "四ᵀᴬ"
        unchanged = list(filter(number, oldrows))
        assert len(unchanged) == 1 and list(filter(number, newrows)) == unchanged
        oldrows = [r for r in oldrows if not number(r)]
        newrows = [r for r in newrows if not number(r)]
        moved = {"野鸡", "三角"}
    old_targets = [row for row in oldrows if row['source_root'] in roots]
    new_targets = [row for row in newrows if row['source_root'] in roots]
    old_by_root = {row['source_root']: row for row in old_targets}
    assert len(old_targets) == len(roots)
    assert set(old_by_root) == roots
    expected = {}
    for root, earlier, current, _ in cases:
        row = old_by_root[root]
        assert (row['kanji'], row['esperanto']) == (earlier, to_unicode_esperanto_root(root))
        expected[current] = dict(row, kanji=current)
        if earlier not in moved:
            expected[earlier] = dict(row, source_line='reverse-alias:' + date)
    for spelling, owner in (archived or {}).items():
        expected[spelling] = dict(old_by_root[owner], kanji=spelling, source_line='reverse-alias:' + date)
    assert len(new_targets) == len(expected) == 2 * len(roots) + len(archived or {}) - len(moved)
    assert {row['kanji']: row for row in new_targets} == expected
    return (
        [row for row in oldrows if row['source_root'] not in roots],
        [row for row in newrows if row['source_root'] not in roots],
    )
