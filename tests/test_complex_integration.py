from src.manager import Manager
from src.models import Parameters
from src.models import Bill
import pytest

def test_apartment_costs():
    manager = Manager(Parameters())
    assert manager.get_apartment_costs("apart-polanka", 2025, 1) == 910.0
    assert manager.get_apartment_costs("apart-polanka", 2025, 2) == 0.0
    assert manager.get_apartment_costs("nieistniejace-mieszkanie", 2025, 1) is None
    assert manager.get_apartment_costs("apart-polanka", 2024, 1) == 0.0


def test_apartment_costs_with_optional_parameters():
    manager = Manager(Parameters())
    manager.bills.append(Bill(
        apartment='apart-polanka',
        date_due='2025-03-15',
        settlement_year=2025,
        settlement_month=2,
        amount_pln=1250.0,
        type='rent'
    ))

    manager.bills.append(Bill(
        apartment='apart-polanka',
        date_due='2024-03-15',
        settlement_year=2024,
        settlement_month=2,
        amount_pln=1150.0,
        type='rent'
    ))

    manager.bills.append(Bill(
        apartment='apart-polanka',
        date_due='2024-02-02',
        settlement_year=2024,
        settlement_month=1,
        amount_pln=222.0,
        type='electricity'
    ))

    costs = manager.get_apartment_costs('apartment-1', 2024, 1)
    assert costs is None

    costs = manager.get_apartment_costs('apart-polanka', 2024, 3)
    assert costs == 0.0

    costs = manager.get_apartment_costs('apart-polanka', 2024, 1)
    assert costs == 222.0

    costs = manager.get_apartment_costs('apart-polanka', 2025, 1)
    assert costs == 910.0
    
    costs = manager.get_apartment_costs('apart-polanka', 2024)
    assert costs == 1372.0

    costs = manager.get_apartment_costs('apart-polanka')
    assert costs == 3532.0

def test_apartment_costs_invalid_month():
    manager = Manager(Parameters())
    with pytest.raises(ValueError):
        manager.get_apartment_costs("apart-polanka", 2025, 13)
    with pytest.raises(ValueError):
        manager.get_apartment_costs("apart-polanka", 2025, 0)
    with pytest.raises(ValueError):
        manager.get_apartment_costs("apart-polanka", 2025, -1)

def test_create_apartment_settlement():
    manager = Manager(Parameters())
    settlement_january = manager.create_apartment_settlement("apart-polanka", 2025, 1)
    assert settlement_january is not None
    assert settlement_january.apartment == "apart-polanka"
    assert settlement_january.year == 2025
    assert settlement_january.month == 1
    assert settlement_january.total_rent_pln == 4200.0
    assert settlement_january.total_bills_pln == 910.0
    assert settlement_january.total_due_pln == 5110.0
    settlement_february = manager.create_apartment_settlement("apart-polanka", 2025, 2)
    assert settlement_february is not None
    assert settlement_february.total_bills_pln == 0.0
    assert settlement_february.total_due_pln == 4200.0
    assert manager.create_apartment_settlement("nieistniejace-mieszkanie", 2025, 1) is None

def test_create_tenant_settlement():
    manager = Manager(Parameters())
    apt_settlement = manager.create_apartment_settlement("apart-polanka", 2025, 1)
    settlements = manager.create_tenant_settlements(apt_settlement)
    assert len(settlements) == 3
    by_tenant = {s.tenant: s for s in settlements}
    assert by_tenant["tenant-1"].rent_pln == 1500.0
    assert by_tenant["tenant-1"].bills_pln == pytest.approx(910.0/3)
    assert by_tenant["tenant-1"].total_due_pln == pytest.approx(1500.0+ 910.0/3)
    assert by_tenant["tenant-1"].balance_pln == pytest.approx(-(1500.0 + 910.0 / 3))
    assert by_tenant["tenant-2"].bills_pln == pytest.approx(910.0/3)
    assert by_tenant["tenant-3"].bills_pln == pytest.approx(910.0/3)

    manager.tenants = {"tenant-1": manager.tenants["tenant-1"]}
    apt_settlement_one = manager.create_apartment_settlement("apart-polanka", 2025, 1)
    settlements_one = manager.create_tenant_settlements(apt_settlement_one)
    assert len(settlements_one) == 1
    assert settlements_one[0].tenant == "tenant-1"
    assert settlements_one[0].bills_pln == 910.0
    assert settlements_one[0].total_due_pln == 2410.0

    manager.tenants = {}
    apt_settlement_none = manager.create_apartment_settlement("apart-polanka", 2025, 1)
    settlements_none = manager.create_tenant_settlements(apt_settlement_none)
    assert settlements_none == []
