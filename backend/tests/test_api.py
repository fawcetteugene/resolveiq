from pydantic import ValidationError
from app.main import app, health, support
from app.models import SupportRequest

def test_health():
    assert health()['status']=='ok'

def test_support_schema():
    response=support(SupportRequest(message='The checkout tax region is blank in Settings.'))
    assert response['citations'][0]['source_id']=='KB-CON-001'

def test_input_validation():
    try:
        SupportRequest(message='x')
    except ValidationError:
        return
    assert False, 'short input should fail validation'

def test_routes_are_registered():
    paths={route.path for route in app.routes}
    assert '/health' in paths and '/api/support' in paths
