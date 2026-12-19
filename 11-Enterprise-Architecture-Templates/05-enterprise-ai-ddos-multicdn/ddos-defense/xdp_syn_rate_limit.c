/*
 * Minimal eBPF/XDP inner-layer short-burst SYN flood protection template.
 *
 * Build on Linux with clang/libbpf:
 *   clang -O2 -g -target bpf -c xdp_syn_rate_limit.c -o xdp_syn_rate_limit.o
 * Attach:
 *   ip link set dev eth0 xdpdrv obj xdp_syn_rate_limit.o sec xdp
 *   (xdpdrv = native driver mode; xdpgeneric only for testing on NICs without XDP support,
 *    since generic mode runs after sk_buff allocation and loses the performance benefit)
 *
 * Design intent: Drop malformed or burst-excess SYN packets at NIC driver level
 * before sk_buff allocation so core payment/API workloads remain isolated.
 */

#include <linux/bpf.h>
#include <linux/if_ether.h>
#include <linux/in.h>
#include <linux/ip.h>
#include <linux/tcp.h>
#include <bpf/bpf_helpers.h>
#include <bpf/bpf_endian.h>

#define SYN_WINDOW_NS       1000000000ULL /* 1 second */
#define SYN_BURST_LIMIT_IP  200           /* Max SYN packets/sec per source IP */

struct syn_rate_state {
    __u64 window_start_ns;
    __u32 count;
};

struct {
    __uint(type, BPF_MAP_TYPE_LRU_HASH);
    __uint(max_entries, 131072);
    __type(key, __u32);
    __type(value, struct syn_rate_state);
} syn_rate_map SEC(".maps");

SEC("xdp")
int xdp_syn_burst_guard(struct xdp_md *ctx) {
    void *data     = (void *)(long)ctx->data;
    void *data_end = (void *)(long)ctx->data_end;

    struct ethhdr *eth = data;
    if ((void *)(eth + 1) > data_end)
        return XDP_PASS;

    if (eth->h_proto != bpf_htons(ETH_P_IP))
        return XDP_PASS;

    struct iphdr *ip = (void *)(eth + 1);
    if ((void *)(ip + 1) > data_end)
        return XDP_PASS;

    if (ip->protocol != IPPROTO_TCP)
        return XDP_PASS;

    if (ip->ihl < 5) /* malformed IPv4 header */
        return XDP_DROP;

    struct tcphdr *tcp = (void *)ip + (ip->ihl * 4);
    if ((void *)(tcp + 1) > data_end)
        return XDP_PASS;

    /* Inspect pure SYN packets (SYN=1, ACK=0) */
    if (!(tcp->syn && !tcp->ack))
        return XDP_PASS;

    __u32 src_ip = ip->saddr;
    __u64 now = bpf_ktime_get_ns();
    struct syn_rate_state *state = bpf_map_lookup_elem(&syn_rate_map, &src_ip);

    if (!state) {
        struct syn_rate_state init = { .window_start_ns = now, .count = 1 };
        bpf_map_update_elem(&syn_rate_map, &src_ip, &init, BPF_ANY);
        return XDP_PASS;
    }

    if (now - state->window_start_ns > SYN_WINDOW_NS) {
        state->window_start_ns = now;
        state->count = 1;
        return XDP_PASS;
    }

    /* Map values are shared across CPUs: increment atomically.
     * (Return value unused so it builds with the default BPF ISA; with -mcpu=v3 you can use it directly.) */
    __sync_fetch_and_add(&state->count, 1);
    if (state->count > SYN_BURST_LIMIT_IP) {
        return XDP_DROP;
    }

    return XDP_PASS;
}

char _license[] SEC("license") = "GPL";
