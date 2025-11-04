from infra.services.reference_service import get_reference_service
from infra.db.unit_of_work import SqlAlchemyUnitOfWork
from infra.db.pg_database import session_factory

# 🔍 List methods
def test_list_features():
    with SqlAlchemyUnitOfWork(session_factory) as uow:
        service = get_reference_service(uow.session)
        assert isinstance(service.list_features(), list)

def test_list_tech_stack():
    with SqlAlchemyUnitOfWork(session_factory) as uow:
        service = get_reference_service(uow.session)
        assert isinstance(service.list_tech_stack(), list)

def test_list_access_roles():
    with SqlAlchemyUnitOfWork(session_factory) as uow:
        service = get_reference_service(uow.session)
        assert isinstance(service.list_access_roles(), list)

def test_list_licenses():
    with SqlAlchemyUnitOfWork(session_factory) as uow:
        service = get_reference_service(uow.session)
        assert isinstance(service.list_licenses(), list)

def test_list_phases():
    with SqlAlchemyUnitOfWork(session_factory) as uow:
        service = get_reference_service(uow.session)
        assert isinstance(service.list_phases(), list)

def test_list_tags():
    with SqlAlchemyUnitOfWork(session_factory) as uow:
        service = get_reference_service(uow.session)
        assert isinstance(service.list_tags(), list)

def test_list_filetypes():
    with SqlAlchemyUnitOfWork(session_factory) as uow:
        service = get_reference_service(uow.session)
        assert isinstance(service.list_filetypes(), list)

def test_list_storage_options():
    with SqlAlchemyUnitOfWork(session_factory) as uow:
        service = get_reference_service(uow.session)
        assert isinstance(service.list_storage_options(), list)

def test_list_priorities():
    with SqlAlchemyUnitOfWork(session_factory) as uow:
        service = get_reference_service(uow.session)
        assert isinstance(service.list_priorities(), list)


# 🆕 Create methods
def test_create_feature():
    with SqlAlchemyUnitOfWork(session_factory) as uow:
        service = get_reference_service(uow.session)
        obj = service.create_feature("SmokeFeature")
        uow.commit()
        assert obj.feature == "SmokeFeature"

def test_create_tech_stack():
    with SqlAlchemyUnitOfWork(session_factory) as uow:
        service = get_reference_service(uow.session)
        obj = service.create_tech_stack("SmokeTech")
        uow.commit()
        assert obj.technology == "SmokeTech"

def test_create_access_role():
    with SqlAlchemyUnitOfWork(session_factory) as uow:
        service = get_reference_service(uow.session)
        obj = service.create_access_role("SmokeRole", "read,write")
        uow.commit()
        assert obj.role == "SmokeRole"
        assert obj.capabilities == "read,write"

def test_create_license():
    with SqlAlchemyUnitOfWork(session_factory) as uow:
        service = get_reference_service(uow.session)
        obj = service.create_license("SmokeLicense", "test license")
        uow.commit()
        assert obj.license_name == "SmokeLicense"
        assert obj.description == "test license"

def test_create_phase():
    with SqlAlchemyUnitOfWork(session_factory) as uow:
        service = get_reference_service(uow.session)
        obj = service.create_phase("SmokePhase", "test phase")
        uow.commit()
        assert obj.phase_name == "SmokePhase"
        assert obj.description == "test phase"

def test_create_tag():
    with SqlAlchemyUnitOfWork(session_factory) as uow:
        service = get_reference_service(uow.session)
        obj = service.create_tag("SmokeTag", "test")
        uow.commit()
        assert obj.tag == "SmokeTag"
        assert obj.category == "test"

def test_create_filetype():
    with SqlAlchemyUnitOfWork(session_factory) as uow:
        service = get_reference_service(uow.session)
        obj = service.create_filetype(".smk", "application/smoke", "test filetype")
        uow.commit()
        assert obj.extension == ".smk"
        assert obj.mime_type == "application/smoke"
        assert obj.description == "test filetype"

def test_create_storage():
    with SqlAlchemyUnitOfWork(session_factory) as uow:
        service = get_reference_service(uow.session)
        obj = service.create_storage("SmokeProvider", "/smoke", "none")
        uow.commit()
        assert obj.provider == "SmokeProvider"
        assert obj.location == "/smoke"
        assert obj.retention_policy == "none"

def test_create_priority():
    with SqlAlchemyUnitOfWork(session_factory) as uow:
        service = get_reference_service(uow.session)
        obj = service.create_priority("SmokePriority")
        uow.commit()
        assert obj.priority_name == "SmokePriority"
