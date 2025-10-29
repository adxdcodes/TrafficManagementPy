from typing import Dict, Callable


class ModelInterface:
    def estimate_resources(self, video_path: str) -> Dict:
        raise NotImplementedError()

    def process(self, video_path: str, output_path: str, on_progress: Callable[[float], None] = None) -> Dict:
        raise NotImplementedError()
