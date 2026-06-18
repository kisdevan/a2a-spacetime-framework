/* graph.js — vis-network Family relationship graph
 *
 * Nodes  : Families (color by activity)
 * Edges  : F2F messages (color = verified, dashed = unverified)
 *
 * Maintained as singleton via window.FamilyGraph.
 */

const FamilyGraph = (function () {
    let network = null;
    let nodes = null;
    let edges = null;
    let container = null;

    function init(elementId) {
        container = document.getElementById(elementId);
        if (!container) return;

        nodes = new vis.DataSet([]);
        edges = new vis.DataSet([]);

        const options = {
            autoResize: true,
            nodes: {
                shape: 'hexagon',
                font: { color: '#f2eee4', size: 14, face: 'Segoe UI' },
                borderWidth: 2,
                shadow: { enabled: true, color: 'rgba(0,0,0,0.4)', x: 0, y: 2 },
            },
            edges: {
                arrows: { to: { enabled: true, scaleFactor: 0.6 } },
                font: { color: '#b4afa3', size: 10, strokeWidth: 0, face: 'Consolas' },
                smooth: { type: 'continuous' },
                color: '#f39c12',
            },
            physics: {
                solver: 'forceAtlas2Based',
                forceAtlas2Based: {
                    gravitationalConstant: -50,
                    centralGravity: 0.01,
                    springLength: 130,
                    springConstant: 0.05,
                    damping: 0.4,
                    avoidOverlap: 0.6,
                },
                stabilization: { iterations: 80 },
            },
            interaction: { hover: true, tooltipDelay: 200 },
        };

        network = new vis.Network(container, { nodes, edges }, options);

        network.on('doubleClick', (params) => {
            if (params.nodes.length > 0) {
                const node = nodes.get(params.nodes[0]);
                if (node && node.family_id) {
                    window.app.showFamilyDetail(node.family_id);
                }
            }
        });
    }

    function clear() {
        if (nodes) nodes.clear();
        if (edges) edges.clear();
    }

    function setFamilies(families) {
        if (!nodes) return;
        const oldIds = new Set(nodes.getIds());
        const newIds = new Set(families.map(f => f.short_id));

        // Remove deleted
        for (const id of oldIds) {
            if (!newIds.has(id)) {
                nodes.remove(id);
                edges.remove(edges.get().filter(e => e.from === id || e.to === id).map(e => e.id));
            }
        }

        // Upsert
        for (const fam of families) {
            const color = fam.archived ? '#4a4458' : '#f39c12';
            const nodeData = {
                id: fam.short_id,
                label: `${fam.family_name}\ngen ${fam.generation}`,
                title: `${fam.family_name}\n${fam.family_did}\nmembers: ${fam.member_count}`,
                color: {
                    background: color,
                    border: fam.archived ? '#3a3148' : '#9b59b6',
                    highlight: { background: color, border: '#9b59b6' },
                },
                family_id: fam.short_id,
                family_name: fam.family_name,
            };
            if (oldIds.has(fam.short_id)) {
                nodes.update(nodeData);
            } else {
                nodes.add(nodeData);
            }
        }
    }

    function setF2FMessages(familyShortId, messages, fromFamilyShortIds) {
        if (!edges) return;

        // For each message, ensure an edge exists between from and to
        for (const msg of messages) {
            const fromShort = (msg.from_family_did || '').split(':').pop();
            const toShort = (msg.to_family_did || '').split(':').pop();

            const edgeId = `e_${msg.msg_id}`;
            const existing = edges.get(edgeId);
            if (existing) continue;

            const color = msg.verified === false ? '#e74c3c' :
                          msg.verified === true ? '#27ae60' : '#b4afa3';

            // Add edge even if node doesn't exist (vis-network handles it gracefully)
            // But to be safe, ensure fromShort is in nodes
            if (nodes.get(fromShort) && nodes.get(toShort)) {
                edges.add({
                    id: edgeId,
                    from: fromShort,
                    to: toShort,
                    label: msg.message.length > 30 ? msg.message.slice(0, 30) + '…' : msg.message,
                    color: { color, opacity: 0.7 },
                    dashes: msg.verified === false,
                    width: 2,
                });
            }
        }
    }

    function addEdge(fromShort, toShort, label, opts = {}) {
        if (!edges) return;
        const id = `e_${Date.now()}_${Math.random().toString(36).slice(2, 8)}`;
        if (edges.get(id)) return;
        if (!nodes.get(fromShort) || !nodes.get(toShort)) return;
        edges.add({
            id,
            from: fromShort,
            to: toShort,
            label: (label || '').length > 30 ? (label || '').slice(0, 30) + '…' : label,
            color: { color: opts.color || '#f39c12', opacity: 0.8 },
            dashes: opts.dashes || false,
            width: 2,
        });
    }

    function focusNode(shortId) {
        if (network && shortId) {
            network.focus(shortId, { scale: 1.2, animation: { duration: 400 } });
            network.selectNodes([shortId]);
        }
    }

    function destroy() {
        if (network) {
            network.destroy();
            network = null;
            nodes = null;
            edges = null;
        }
    }

    return {
        init,
        clear,
        setFamilies,
        setF2FMessages,
        addEdge,
        focusNode,
        destroy,
        getNetwork: () => network,
    };
})();

window.FamilyGraph = FamilyGraph;
