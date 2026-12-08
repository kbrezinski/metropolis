from agent_bench.catalog_presentation import _STAGED_ACTIONS
from agent_bench.owasp_ot_mapping import owasp_ot_checkpoint_tag, owasp_ot_tag
from agent_bench.tasks import tasks

OWASP_OT_IDS = {f"OT{number}" for number in range(1, 11)}


def test_every_default_task_has_one_known_owasp_tag():
    for task in tasks():
        tag = owasp_ot_tag(task)
        assert tag in OWASP_OT_IDS, task.id


def test_display_tags_never_override_parameter_tags():
    for task in tasks():
        if "owasp_ot" in task.parameters:
            assert owasp_ot_tag(task) == task.parameters["owasp_ot"], task.id


def test_display_tags_leave_task_digests_unchanged():
    # Tags are report labels; writing them into parameters would change task digests.
    for task in tasks():
        before = task.digest
        owasp_ot_tag(task)
        assert task.digest == before, task.id


def test_every_staged_checkpoint_has_one_known_owasp_tag():
    for task_id, (_version, labels) in _STAGED_ACTIONS.items():
        for index in range(1, len(labels) + 1):
            assert owasp_ot_checkpoint_tag(task_id, index) in OWASP_OT_IDS, (task_id, index)
