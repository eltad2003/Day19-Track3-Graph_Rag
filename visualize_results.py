"""Generate graph visualization and analysis plots."""
import matplotlib.pyplot as plt
import networkx as nx
from pathlib import Path
import pandas as pd
from src.graph_construction import build_graph_from_triples


def visualize_graph(triples_csv: str, out_path: str = "report/graph_visualization.png"):
    """Create a visualization of the constructed graph."""
    g = build_graph_from_triples(triples_csv)

    # Create figure with larger size
    fig, ax = plt.subplots(figsize=(14, 10))

    # Use spring layout for better visualization
    pos = nx.spring_layout(g, k=2, iterations=50, seed=42)

    # Draw the graph
    nx.draw_networkx_nodes(
        g, pos, node_color='lightblue', node_size=800, ax=ax)
    nx.draw_networkx_labels(g, pos, font_size=8, ax=ax)

    # Draw edges with labels
    edges = nx.draw_networkx_edges(g, pos, edge_color='gray', arrows=True,
                                   arrowsize=20, ax=ax, width=1.5)

    # Add edge labels
    edge_labels = {}
    for u, v, k, d in g.edges(keys=True, data=True):
        rel = d.get('relation', k)
        edge_labels[(u, v)] = rel
    nx.draw_networkx_edge_labels(g, pos, edge_labels, font_size=6, ax=ax)

    ax.set_title("Tech Company Knowledge Graph\n(Nodes: Companies/People, Edges: Relations)",
                 fontsize=14, fontweight='bold')
    ax.axis('off')
    plt.tight_layout()

    # Save figure
    Path(out_path).parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(out_path, dpi=150, bbox_inches='tight')
    print(f"Graph visualization saved to {out_path}")

    # Print graph statistics
    print(f"\n=== Graph Statistics ===")
    print(f"Nodes: {g.number_of_nodes()}")
    print(f"Edges: {g.number_of_edges()}")
    print(
        f"Average degree: {2 * g.number_of_edges() / g.number_of_nodes():.2f}")
    print(f"Density: {nx.density(g):.3f}")

    return g


def analyze_benchmark_results(results_csv: str = "result/results.csv"):
    """Analyze and visualize benchmark results."""
    df = pd.read_csv(results_csv)

    # Create comparison visualizations
    fig, axes = plt.subplots(2, 2, figsize=(14, 10))

    # 1. Response time comparison
    ax1 = axes[0, 0]
    graph_times = df['graph_time_s'].values * 1000  # convert to ms
    flat_times = df['flat_time_s'].values * 1000
    x = range(len(df))
    ax1.plot(x, graph_times, marker='o', label='GraphRAG', linewidth=2)
    ax1.plot(x, flat_times, marker='s', label='Flat RAG', linewidth=2)
    ax1.set_xlabel('Question ID')
    ax1.set_ylabel('Response Time (ms)')
    ax1.set_title('Response Time Comparison')
    ax1.legend()
    ax1.grid(True, alpha=0.3)

    # 2. Average time comparison
    ax2 = axes[0, 1]
    avg_times = [graph_times.mean(), flat_times.mean()]
    systems = ['GraphRAG', 'Flat RAG']
    bars = ax2.bar(systems, avg_times, color=['blue', 'green'], alpha=0.7)
    ax2.set_ylabel('Average Time (ms)')
    ax2.set_title('Average Response Time')
    for bar, val in zip(bars, avg_times):
        height = bar.get_height()
        ax2.text(bar.get_x() + bar.get_width()/2., height,
                 f'{val:.3f}ms', ha='center', va='bottom')

    # 3. Time distribution (box plot)
    ax3 = axes[1, 0]
    ax3.boxplot([graph_times, flat_times], labels=systems)
    ax3.set_ylabel('Response Time (ms)')
    ax3.set_title('Response Time Distribution')
    ax3.grid(True, alpha=0.3, axis='y')

    # 4. Statistics table
    ax4 = axes[1, 1]
    ax4.axis('off')
    stats_data = [
        ['Metric', 'GraphRAG', 'Flat RAG'],
        ['Avg Time (ms)', f'{graph_times.mean():.3f}',
         f'{flat_times.mean():.3f}'],
        ['Min Time (ms)', f'{graph_times.min():.3f}',
         f'{flat_times.min():.3f}'],
        ['Max Time (ms)', f'{graph_times.max():.3f}',
         f'{flat_times.max():.3f}'],
        ['Std Dev (ms)', f'{graph_times.std():.3f}',
         f'{flat_times.std():.3f}'],
        ['Speedup', '1.0x', f'{graph_times.mean() / flat_times.mean():.1f}x'],
    ]
    table = ax4.table(cellText=stats_data, cellLoc='center', loc='center',
                      colWidths=[0.3, 0.35, 0.35])
    table.auto_set_font_size(False)
    table.set_fontsize(10)
    table.scale(1, 2)
    # Header formatting
    for i in range(3):
        table[(0, i)].set_facecolor('#40466e')
        table[(0, i)].set_text_props(weight='bold', color='white')
    ax4.set_title('Benchmark Statistics', pad=20, fontweight='bold')

    plt.tight_layout()
    plt.savefig("report/benchmark_analysis.png", dpi=150, bbox_inches='tight')
    print(f"Benchmark analysis saved to report/benchmark_analysis.png")

    # Print summary
    print(f"\n=== Benchmark Summary ===")
    print(f"Total questions: {len(df)}")
    print(f"GraphRAG avg time: {graph_times.mean():.3f}ms")
    print(f"Flat RAG avg time: {flat_times.mean():.3f}ms")
    print(
        f"Speedup factor: {graph_times.mean() / flat_times.mean():.1f}x (Flat RAG faster)")

    return df


if __name__ == '__main__':
    print("Generating visualizations...")
    visualize_graph('data/triples.csv')
    analyze_benchmark_results('result/results.csv')
    print("Done!")
