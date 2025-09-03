from page_replacement import FIFO, LRU, Optimal

class MemoryManager:
    def __init__(self, frame_count):  # <-- Fixed constructor
        self.frame_count = frame_count
        self.tlb_misses = 0

    def simulate(self, reference_string, algorithm, use_tlb, use_segmentation):
        if algorithm == "FIFO":
            algo = FIFO(self.frame_count)
        elif algorithm == "LRU":
            algo = LRU(self.frame_count)
        else:
            algo = Optimal(self.frame_count)

        steps, page_faults = algo.run(reference_string)

        output = f"📕 {algorithm} Simulation:\n"
        for i, frame in enumerate(steps):
            padded = frame.copy()
            while len(padded) < self.frame_count:
                padded.insert(0, "-")
            output += f"Step {i+1:>2}: {padded}\n"
        output += f"Total Page Faults: {page_faults}\n"

        if use_tlb:
            output += self.simulate_tlb(reference_string)
        if use_segmentation:
            output += self.simulate_segmentation(reference_string)

        return output, page_faults, steps

    def simulate_tlb(self, reference_string):
        tlb = {}
        hit, miss = 0, 0
        output = "\n📗 TLB Simulation:\n"
        for page in reference_string:
            if page in tlb:
                hit += 1
            else:
                miss += 1
                if len(tlb) >= 4:
                    tlb.pop(next(iter(tlb)))
                tlb[page] = True
        self.tlb_misses = miss
        output += f"TLB Hits: {hit}, TLB Misses: {miss}\n"
        return output

    def simulate_segmentation(self, reference_string):
        segments = {i: (i * 10, i * 10 + 9) for i in range(5)}
        output = "\n📘 Segmentation Simulation:\n"
        for addr in reference_string:
            for seg, (start, end) in segments.items():
                if start <= addr <= end:
                    output += f"Address {addr} in Segment {seg} ({start}-{end})\n"
                    break
            else:
                output += f"Address {addr} is Invalid\n"
        return output
