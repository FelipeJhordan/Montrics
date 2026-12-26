"""GPU NVIDIA via NVML. Serve para GTX e demais placas do driver NVIDIA no Linux e no Windows."""

import logging
from typing import Optional

from .core import GpuProvider, GpuTelemetry

logger = logging.getLogger("montrics_daemon.hardware_monitor.gpu.nvml")


class NvmlGpuProvider(GpuProvider):
    """Lê uso, clock gráfico, temperatura e VRAM dedicada. ``vram_shared`` fica 0.

    A NVIDIA não expõe um contador equivalente ao GTT da AMD. O campo permanece
    no schema para o payload não mudar.
    """

    def __init__(
        self,
        gpu_id: str,
        nvml=None,
        index: Optional[int] = None,
        pci_bus_id: Optional[str] = None,
    ):
        super().__init__(gpu_id=gpu_id)
        self._nvml = nvml
        self._index = index
        self._pci_bus_id = pci_bus_id
        self._handle = None
        self._opened = False

    def open(self) -> None:
        if self._opened:
            return
        if self._nvml is None:
            raise RuntimeError("NVML library is not loaded")
        self._nvml.nvmlInit()
        try:
            if self._index is not None:
                self._handle = self._nvml.nvmlDeviceGetHandleByIndex(self._index)
            else:
                self._handle = self._nvml.nvmlDeviceGetHandleByPciBusId(self._pci_bus_id)
        except Exception:
            try:
                self._nvml.nvmlShutdown()
            except Exception:
                logger.debug("NVML shutdown after failed open", exc_info=True)
            raise
        self._opened = True

    def close(self) -> None:
        if not self._opened:
            return
        self._opened = False
        self._handle = None
        try:
            self._nvml.nvmlShutdown()
        except Exception:
            logger.debug("NVML shutdown failed", exc_info=True)

    def read(self) -> GpuTelemetry:
        self.open()
        nvml = self._nvml
        handle = self._handle
        util = nvml.nvmlDeviceGetUtilizationRates(handle)
        clock = nvml.nvmlDeviceGetClockInfo(handle, nvml.NVML_CLOCK_GRAPHICS)
        temp = nvml.nvmlDeviceGetTemperature(handle, nvml.NVML_TEMPERATURE_GPU)
        memory = nvml.nvmlDeviceGetMemoryInfo(handle)
        return GpuTelemetry(
            use=int(util.gpu),
            clock=int(clock),
            temp=int(temp),
            vram_use=round(int(memory.used) / (1024**2)),
            vram_shared=0,
        )
