"""Learn event representations from daily cooccurence."""

from pathlib import Path

from da_server.data_process.df_aggregate import agg_duration_per_day
from da_server.data_process.df_exprs import expr_evt_date, expr_evt_duration
from da_server.data_repository import DataRepository
from da_server.datamodels.app_config import AppConfig
from da_server.ml.skl_pipeline import make_dim_red_pipe
from da_server.plotting.pygal_plot import simple_scatter


def _main() -> None:
    config = AppConfig.load("./cfg_cli.toml")
    data = DataRepository(config.get_file_registry())
    print(config)

    # load all events
    # id, type_id, start_utc, start_offset_s, end_utc, end_offset_s, location_id
    evts = data.load_evts(config.max_items)
    evt_types = data.load_evttypes()

    # Add useful columns
    evts = evts.with_columns(expr_evt_date(offset_h=3), expr_evt_duration())

    # evts = evts.join(evt_types, left_on="type_id", right_on="id")
    type_name_map: dict[int, str] = {
        i: name for i, name in evt_types.select("id", "name").iter_rows()
    }

    print(evts.select("type_id", "start_utc", "end_utc", "date", "duration").describe())

    evts_agg = agg_duration_per_day(evts, type_names=type_name_map)
    print(evts_agg)

    # Count matrix (N_evt, N_type)
    X = evts_agg.drop("date").to_numpy()

    emb_names = [type_name_map[int(i)] for i in evts_agg.drop("date").columns]
    # Compute embeddings by normalizing and dim-reducing counts.
    print(f"Computing embeddings from data {X.shape=}")
    pipe = make_dim_red_pipe("std", "pca", transp_between=True, ncomp=16)
    evt_embs = pipe.fit_transform(X)  # (N_evt, ncomp)
    print(f"{evt_embs.shape=}")

    # reduce again for scatter-visualization
    evt_embs_2d = make_dim_red_pipe(
        "std", "pca", norm_out="std", ncomp=2
    ).fit_transform(evt_embs)
    chart = simple_scatter(
        {name: evt_embs_2d[i : i + 1, :2] for i, name in enumerate(emb_names)},
        show_legend=False,
    )
    Path("embs.svg").write_text(chart)


_main()
