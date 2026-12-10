from unittest import mock

from .utils import MockEnvironment


class TestDownloadSummary:
    """The "Done." summary line's average speed (#1516)."""

    def _summary(self, display_cls, total, at, steps, time_spent):
        from io import StringIO
        from rich.console import Console
        out = StringIO()
        display = display_cls(MockEnvironment())
        console = Console(file=out, force_terminal=False, width=200)
        with mock.patch.object(
            type(display), 'console',
            new_callable=mock.PropertyMock, return_value=console
        ):
            display.start(total=total, at=at, description='Downloading')
            display.update(steps)
            display.stop(time_spent)
        return out.getvalue().strip().splitlines()[-1]

    def test_progress_display_fresh_download_speed(self):
        from httpie.output.ui.rich_progress import ProgressDisplay
        summary = self._summary(ProgressDisplay, 100_000, 0, 100_000, 2.0)
        assert summary.startswith('Done. 100.0 kB in ')
        assert summary.endswith('(50.0 kB/s)')

    def test_progress_display_resumed_download_speed(self):
        # Resumed at 90 %: only the last 10 kB were transferred in 2 s.
        from httpie.output.ui.rich_progress import ProgressDisplay
        summary = self._summary(ProgressDisplay, 100_000, 90_000, 10_000, 2.0)
        assert summary.startswith('Done. 100.0 kB in ')
        assert summary.endswith('(5.0 kB/s)')

    def test_status_display_resumed_download_speed(self):
        # Unknown total size (spinner instead of a progress bar).
        from httpie.output.ui.rich_progress import StatusDisplay
        summary = self._summary(StatusDisplay, None, 90_000, 10_000, 2.0)
        assert summary.startswith('Done. 100.0 kB in ')
        assert summary.endswith('(5.0 kB/s)')

    def test_progress_display_resumed_nothing_new(self):
        # Interrupted right after resuming: nothing transferred this run.
        from httpie.output.ui.rich_progress import ProgressDisplay
        summary = self._summary(ProgressDisplay, 100_000, 90_000, 0, 2.0)
        assert summary.startswith('Interrupted. 90.0 kB in ')
        assert summary.endswith('(0.0 bytes/s)')
