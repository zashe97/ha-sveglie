"""HA 2026.12+: il satellite suona tramite l'entità timer_list, non più tramite il TimerManager."""

from __future__ import annotations

from unittest.mock import AsyncMock, MagicMock

from custom_components.sveglie.suonata import EntitaDispositivo, Suonata
from homeassistant.exceptions import HomeAssistantError


def _suonata(timer_list: str | None) -> Suonata:
    s = Suonata.__new__(Suonata)
    s.hass = MagicMock()
    s.hass.services.async_call = AsyncMock()
    s.hass.data = {}
    s.device_id = "dev"
    s.nome = "sveglia"
    s.entita = EntitaDispositivo(timer_list=timer_list)
    return s


async def test_usa_timer_list() -> None:
    s = _suonata("timer_list.camera_timers")
    assert await s._avvia_suono() is True
    s.hass.services.async_call.assert_awaited_once_with(
        "timer_list", "create_timer",
        {"entity_id": "timer_list.camera_timers", "name": "sveglia", "duration": {"seconds": 1}},
        blocking=True,
    )


async def test_errore_timer_list_e_niente_gestore_va_al_piano_b() -> None:
    s = _suonata("timer_list.camera_timers")
    s.hass.services.async_call.side_effect = HomeAssistantError("no")
    assert await s._avvia_suono() is False


async def test_senza_timer_list_e_senza_gestore() -> None:
    s = _suonata(None)
    assert await s._avvia_suono() is False
    s.hass.services.async_call.assert_not_awaited()
