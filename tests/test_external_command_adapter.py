"""0.2.2: another Home Assistant vacuum command during Dobby's own job."""
import asyncio
import pytest
from test_adapter import adapter
from test_gestures import configured, NOW


def with_active(adapter):
    m, c, h, calls = configured(adapter)
    asyncio.run(c._gesture('binary_sensor.wall'))
    uid = c.engine.jobs[0]['uid']
    c.engine.active = {'uid': uid, 'name': 'Room', 'phase': 'cleaning'}
    return c


def test_other_command_docks_and_keeps_room_pending(adapter):
    c = with_active(adapter)
    asyncio.run(c._external_interference())
    assert c.engine.active['phase'] == 'aborting' and c.engine.active['failed']
    assert c.engine.jobs[0]['status'] == 'needs_action'
    assert 'Another Home Assistant command' in c.engine.issue['message']
    assert not c.engine.fault


@pytest.mark.parametrize('state', ['held_since', 'hold_cleared'])
def test_command_while_a_person_fixes_the_robot_is_left_alone(adapter, state):
    c = with_active(adapter)
    c.engine.active[state] = NOW
    asyncio.run(c._external_interference())
    assert c.engine.active['phase'] == 'cleaning' and c.engine.issue is None
