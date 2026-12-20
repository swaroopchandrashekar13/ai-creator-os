"""Growth data: the read-only numbers the growth agent learns from (docs/GROWTH.md).

signin.py   a read-only YouTube sign-in per channel, kept apart from the upload sign-in
collect.py  the daily pull: uploads, per-video totals with day-2/7/28 checkpoints, traffic sources, retention,
            channel days, comments, and the Reporting API's impressions and click-through rate
recipes.py  what went into each video, so results can be tied to choices

Nothing in this package can upload, edit, comment or change a setting on YouTube."""
