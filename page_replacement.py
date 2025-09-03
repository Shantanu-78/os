class FIFO:
    def __init__(self, frame_count):
        self.frame_count = frame_count

    def run(self, reference_string):
        frames = []
        steps = []
        page_faults = 0

        for page in reference_string:
            if page not in frames:
                if len(frames) >= self.frame_count:
                    frames.pop(0)
                frames.append(page)
                page_faults += 1
            steps.append(frames.copy())
        return steps, page_faults


class LRU:
    def __init__(self, frame_count):
        self.frame_count = frame_count

    def run(self, reference_string):
        frames = []
        steps = []
        page_faults = 0

        for page in reference_string:
            if page in frames:
                frames.remove(page)
            elif len(frames) >= self.frame_count:
                frames.pop(0)
                page_faults += 1
            else:
                page_faults += 1
            frames.append(page)
            steps.append(frames.copy())
        return steps, page_faults


class Optimal:
    def __init__(self, frame_count):
        self.frame_count = frame_count

    def run(self, reference_string):
        frames = []
        steps = []
        page_faults = 0

        for i in range(len(reference_string)):
            page = reference_string[i]
            if page not in frames:
                if len(frames) < self.frame_count:
                    frames.append(page)
                else:
                    future = reference_string[i+1:]
                    indices = [future.index(p) if p in future else float('inf') for p in frames]
                    frames[indices.index(max(indices))] = page
                page_faults += 1
            steps.append(frames.copy())
        return steps, page_faults
