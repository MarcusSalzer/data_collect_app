"""Learn event representations from daily cooccurence."""

from da_server.data_process.df_aggregate import agg_duration_per_day
from da_server.data_process.df_exprs import expr_evt_date, expr_evt_duration
from da_server.datamodels.app_config import AppConfig
from da_server.io.load import load_evts_df
from da_server.ml.skl_pipeline import make_dim_red_pipe


def _main() -> None:
    config = AppConfig.load("./cfg_cli.toml")
    print(config)

    # load all events
    # id, type_id, start_utc, start_offset_s, end_utc, end_offset_s, location_id
    evts = load_evts_df(cfg.data_dir / "events_all.csv", max_count=cfg.max_evts)
    # Add useful columns
    evts = evts.with_columns(expr_evt_date(offset_h=3), expr_evt_duration())

    print(evts.select("type_id", "start_utc", "end_utc", "date", "duration").describe())

    evts_agg = agg_duration_per_day(evts)
    print(evts_agg)

    # Count matrix (N_evt, N_type)
    X = evts_agg.drop("date").to_numpy()

    # Compute embeddings by normalizing and dim-reducing counts.
    print(f"Computing embeddings from data {X.shape=}")
    pipe = make_dim_red_pipe("std", "pca", transp_between=True, ncomp=16)
    evt_embs = pipe.fit_transform(X)
    print(f"{evt_embs.shape=}")


_main()
