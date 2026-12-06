# __PAPER__

Working title: _TBD_ · Venue: _TBD_ · Status: in progress

## Layout

| Path | Contents |
|---|---|
| `configs/` | Run configs. `base.yaml` is a copy of the BigData 2026 pilot config with a new `run_id`. |
| `data/runs/<run_id>/` | Pipeline outputs (written by the platform when run from this folder) |
| `reports/<run_id>/` | Per-run reports, paper tables |
| `reviews/` | Human-review sheets and labels |
| `scripts/` | Analysis code used only by this paper |
| `paper/` | LaTeX source, figures, compiled PDF |
| `notes/` | Drafts and notes |

## Run

```bash
cd papers/__PAPER__
make build seeds evaluate report      # or: ../../.venv/bin/python -m ragfailbench <cmd> -c configs/base.yaml
```

Code that other papers could use goes in `src/ragfailbench/`, with tests; analysis used only by this
paper stays in `scripts/` here.

## Reproduce

_Map each table and figure to the file that produces it._
