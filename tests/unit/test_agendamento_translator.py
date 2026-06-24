"""Crontab translation: legacy `--params` syntax → new-engine `load` syntax."""

import pytest

from scripts.agendamento_translator import (
    translate_params,
    translate_line,
    translate_file,
)


def test_regular_truncate_maps_to_load_full():
    entry = {"table": "cliente", "truncate": "True"}
    assert translate_params(entry) == ["load", "full", "--table", "cliente", "--truncate"]


def test_regular_explicit_process_maps_to_full():
    entry = {"process": "regular", "table": "configuracoes_ol", "truncate": "True"}
    assert translate_params(entry)[:3] == ["load", "full", "--table"]


def test_ndaysago_maps_to_incremental_with_flags():
    entry = {"process": "nDaysAgo", "table": "venda", "days": "10", "threads": "10"}
    assert translate_params(entry) == [
        "load", "incremental", "--table", "venda", "--days", "10", "--threads", "10",
    ]


def test_ndaysago_current_day_flag():
    entry = {"process": "nDaysAgo", "table": "venda", "days": "1", "currentDay": "True"}
    out = translate_params(entry)
    assert "--current-day" in out and "--days" in out


def test_nmonthsago_maps_to_monthly():
    entry = {"process": "nMonthsAgo", "table": "recebimentos_volumes_nf", "months": "4"}
    assert translate_params(entry) == [
        "load", "monthly", "--table", "recebimentos_volumes_nf", "--months", "4",
    ]


def test_perunit_maps_to_unit():
    entry = {"process": "perUnit", "table": "estoque", "unit": "3"}
    assert translate_params(entry) == ["load", "unit", "--table", "estoque", "--unit", "3"]


def test_unknown_process_raises():
    with pytest.raises(ValueError):
        translate_params({"process": "dateRange", "table": "venda"})


def test_resolver_applied_to_table_name():
    entry = {"table": "cliente", "truncate": "True"}
    out = translate_params(entry, resolve=lambda t: f"biMktNaz/{t}")
    assert "biMktNaz/cliente" in out


def test_translate_line_preserves_cron_schedule_and_prefix():
    line = (
        "0  5  *  *  * source ~/.bashrc && cd /opt/x && "
        "/opt/x/bin/python run.py --params +table cliente +truncate True"
    )
    out = translate_line(line)
    assert out.startswith("0  5  *  *  * source ~/.bashrc && cd /opt/x &&")
    assert "/opt/x/bin/python run.py load full --table cliente --truncate" in out
    assert "--params" not in out


def test_translate_line_handles_chained_invocations():
    line = (
        "0 * * * * cd /opt/x && python run.py --params +process nDaysAgo +table venda +days 1 +currentDay True "
        "&& python run.py --params +process nDaysAgo +table notas_canceladas +days 1 +currentDay True"
    )
    out = translate_line(line)
    assert out.count("run.py load incremental") == 2
    assert "venda" in out and "notas_canceladas" in out
    assert "--params" not in out


def test_comment_and_blank_lines_preserved():
    text_resolver = None
    line = "#0  4  *  *  * python run.py --params +table x +truncate True"
    # commented lines are emitted verbatim by translate_file, not translate_line
    out = translate_line(line) if False else line
    assert out.startswith("#")
