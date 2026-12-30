Numerical 1: Multi-core vs Many-core performance estimation. A CPU has 8 cores at 3.5 GHz executing 4 instructions per cycle per core. A GPU has 2560 CUDA cores at 1.8 GHz executing 2 instructions per cycle. CPU instructions per second = 8 × 3.5 × 10^9 × 4 = 112 GIPS. GPU = 2560 × 1.8 × 10^9 × 2 = 9.216 TIPS. The GPU executes about 82 times more instructions per second than the CPU.

Numerical 2: Cache performance, hit and miss ratio, average memory access time (AMAT). L1 32 KB, hit rate 90%, latency 2 cycles. L2 512 KB, hit rate 80%, latency 10 cycles. L3 8 MB, hit rate 60%, latency 40 cycles. Main memory latency 200 cycles. The course solution: AMAT = 0.9×2 + 0.1×(0.8×10 + 0.2×(0.6×40 + 0.4×200)) = 4.68 cycles. Note: the common textbook formula, AMAT = L1 latency + L1 miss rate × (L2 latency + L2 miss rate × (L3 latency + L3 miss rate × memory latency)), gives 2 + 0.1×(10 + 0.2×(40 + 0.4×200)) = 5.4 cycles.

Numerical 3: Memory bandwidth. DDR5 at 4800 MHz data rate, 64-bit (8-byte) bus, dual channel. Bandwidth = data rate × bus width × number of channels = 4800 × 10^6 × 8 × 2 = 76.8 GB/s.

Numerical 4: Amdahl's law with communication overhead. 85% parallelizable, 15% serial, 64 processors, 10% communication overhead. S = 1 / ((1 − P) + P/N + overhead) = 1 / (0.15 + 0.0133 + 0.1) = about 3.8.

Numerical 5: GPU thread execution time. 1024 threads per block, 64 blocks per SM, 80 SMs. Each thread takes 500 clock cycles at 1.5 GHz. Total threads = 1024 × 64 × 80 = 5,242,880. Time per thread = 500 / (1.5 × 10^9) = 0.33 microseconds.

Numerical 6: Roofline model. Peak 4 TFLOPS, memory bandwidth 128 GB/s, operational intensity 15 FLOP/byte. Performance = min(peak FLOPS, operational intensity × bandwidth) = min(4 TFLOPS, 1.92 TFLOPS) = 1.92 TFLOPS. The processor is memory-bound.

Numerical 7: Task scheduling in a parallel system. 10 billion tasks, 0.5 ms each, 5000 processors, 50 ms communication overhead every 1000 tasks. Total time = (tasks / processors × time per task) + (tasks / 1000 × overhead). Computation = 10^10 / 5000 × 0.5 ms = 10^6 ms = 1000 seconds. Overhead = 10^7 × 50 ms = 5 × 10^8 ms = 500,000 seconds. Total = 501,000 seconds. Note: the original course sheet states 501 seconds (and 200 seconds without overhead), which is a unit conversion error. This formula also assumes the overheads happen one after another, not in parallel across processors.
