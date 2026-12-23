"""Failed BIOS/IOP captures, each carrying what it had traced."""


class BiosCaptureError(RuntimeError):
    def __init__(self, message: str, trace: dict[str, object] | None = None) -> None:
        super().__init__(message)
        self.trace = trace


class BiosGameLoadCaptureError(BiosCaptureError):
    pass


class BiosGameSaveCaptureError(BiosCaptureError):
    pass


class BiosMissionCaptureError(BiosCaptureError):
    pass


class BiosShellShutdownCaptureError(BiosCaptureError):
    pass
