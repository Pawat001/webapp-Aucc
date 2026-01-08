/**
 * Interactive Network Graph with Vis.js
 * Advanced filtering capabilities for Novel Similarity Analysis
 */

class InteractiveNetwork {
  constructor() {
    this.network = null;
    this.nodes = null;
    this.edges = null;
    this.allNodes = [];
    this.allEdges = [];
    this.genres = [];
    this.filterState = {
      threshold: 0,
      bestMatchOnly: false,
      selectedGenres: new Set(),
      searchTerm: ''
    };
    this.debounceTimer = null; // For slider debouncing
  }

  /**
   * Initialize the interactive network graph
   */
  init(networkData) {
    if (!networkData || !networkData.nodes || !networkData.edges) {
      console.error('Invalid network data');
      return;
    }

    this.allNodes = networkData.nodes;
    this.allEdges = networkData.edges;
    this.genres = networkData.genres || [];

    // Create DataSets for dynamic filtering
    this.nodes = new vis.DataSet(this.allNodes);
    this.edges = new vis.DataSet(this.allEdges);

    // Get container
    const container = document.getElementById('networkContainer');
    if (!container) {
      console.error('Network container not found');
      return;
    }

    // Configure network options
    const options = {
      nodes: {
        font: {
          size: 14,
          face: 'Arial',
          color: '#333333'
        },
        borderWidth: 2,
        shadow: {
          enabled: true,
          color: 'rgba(0,0,0,0.2)',
          size: 5,
          x: 2,
          y: 2
        }
      },
      edges: {
        smooth: {
          type: 'cubicBezier',
          forceDirection: 'horizontal',
          roundness: 0.4
        },
        arrows: {
          to: {
            enabled: false
          }
        },
        font: {
          size: 11,
          align: 'middle'
        }
      },
      physics: {
        enabled: true,
        hierarchicalRepulsion: {
          centralGravity: 0.0,
          springLength: 200,
          springConstant: 0.01,
          nodeDistance: 180,
          damping: 0.09
        },
        maxVelocity: 50,
        solver: 'hierarchicalRepulsion',
        timestep: 0.5,
        stabilization: {
          enabled: true,
          iterations: 1000,
          updateInterval: 25
        }
      },
      layout: {
        hierarchical: {
          enabled: true,
          direction: 'LR',
          sortMethod: 'directed',
          levelSeparation: 300,
          nodeSpacing: 150
        }
      },
      interaction: {
        hover: true,
        tooltipDelay: 100,
        zoomView: true,
        dragView: true
      }
    };

    // Create network
    const data = {
      nodes: this.nodes,
      edges: this.edges
    };

    this.network = new vis.Network(container, data, options);

    // Setup event listeners
    this.setupEventListeners();

    // Initialize genre filters
    this.initializeGenreFilters();

    console.log('✅ Interactive network initialized with', this.allNodes.length, 'nodes and', this.allEdges.length, 'edges');
  }

  /**
   * Setup network event listeners
   */
  setupEventListeners() {
    // Click event to show node details
    this.network.on('click', (params) => {
      if (params.nodes.length > 0) {
        const nodeId = params.nodes[0];
        const node = this.nodes.get(nodeId);
        this.showNodeDetails(node);
      }
    });

    // Hover effect
    this.network.on('hoverNode', () => {
      document.getElementById('networkContainer').style.cursor = 'pointer';
    });

    this.network.on('blurNode', () => {
      document.getElementById('networkContainer').style.cursor = 'default';
    });
  }

  /**
   * Initialize genre filter checkboxes
   */
  initializeGenreFilters() {
    const container = document.getElementById('genreFilters');
    if (!container) return;

    // Initialize all genres as selected
    this.genres.forEach(genre => {
      this.filterState.selectedGenres.add(genre);
    });

    container.innerHTML = this.genres.map(genre => `
      <label class="flex items-center cursor-pointer hover:bg-gray-50 p-2 rounded transition-colors">
        <input type="checkbox" checked 
               onchange="window.interactiveNetwork.toggleGenre('${genre}', this.checked)"
               class="w-4 h-4 text-blue-600 bg-gray-100 border-gray-300 rounded focus:ring-blue-500" />
        <span class="ml-2 text-sm text-gray-700">${genre}</span>
      </label>
    `).join('');
  }

  /**
   * Update similarity threshold filter (debounced for slider smoothness)
   */
  updateSimilarityThreshold(value) {
    const threshold = parseFloat(value) / 100;
    document.getElementById('thresholdValue').textContent = `${value}%`;
    
    // Debounce filter application for smooth slider UX
    clearTimeout(this.debounceTimer);
    this.debounceTimer = setTimeout(() => {
      this.filterState.threshold = threshold;
      this.applyFilters();
    }, 150); // 150ms debounce
  }

  /**
   * Toggle best match only mode
   */
  toggleBestMatchOnly(enabled) {
    this.filterState.bestMatchOnly = enabled;
    this.applyFilters();
  }

  /**
   * Toggle genre filter
   */
  toggleGenre(genre, enabled) {
    if (enabled) {
      this.filterState.selectedGenres.add(genre);
    } else {
      this.filterState.selectedGenres.delete(genre);
    }
    this.applyFilters();
  }

  /**
   * Search and highlight nodes
   */
  searchAndHighlight(searchTerm) {
    this.filterState.searchTerm = searchTerm.toLowerCase().trim();
    
    if (!this.filterState.searchTerm) {
      // Reset highlight
      this.nodes.forEach(node => {
        this.nodes.update({
          id: node.id,
          opacity: 1,
          font: { size: 14, color: '#333333' }
        });
      });
      this.edges.forEach(edge => {
        this.edges.update({
          id: edge.id,
          color: { opacity: 0.6 }
        });
      });
      return;
    }

    // Find matching nodes
    const matchingNodes = new Set();
    const connectedNodes = new Set();

    this.nodes.forEach(node => {
      if (node.label.toLowerCase().includes(this.filterState.searchTerm) ||
          node.title.toLowerCase().includes(this.filterState.searchTerm)) {
        matchingNodes.add(node.id);
        
        // Find connected neighbors
        this.edges.forEach(edge => {
          if (edge.from === node.id) {
            connectedNodes.add(edge.to);
            connectedNodes.add(node.id);
          } else if (edge.to === node.id) {
            connectedNodes.add(edge.from);
            connectedNodes.add(node.id);
          }
        });
      }
    });

    // Update node appearance
    this.nodes.forEach(node => {
      const isHighlighted = connectedNodes.has(node.id);
      const isMatch = matchingNodes.has(node.id);
      
      this.nodes.update({
        id: node.id,
        opacity: isHighlighted ? 1 : 0.2,
        font: {
          size: isMatch ? 18 : 14,
          color: isMatch ? '#EF4444' : '#333333',
          bold: isMatch
        }
      });
    });

    // Update edge appearance
    this.edges.forEach(edge => {
      const isHighlighted = connectedNodes.has(edge.from) && connectedNodes.has(edge.to);
      this.edges.update({
        id: edge.id,
        color: { opacity: isHighlighted ? 0.8 : 0.1 }
      });
    });

    // Focus on first match
    if (matchingNodes.size > 0) {
      const firstMatch = Array.from(matchingNodes)[0];
      this.network.focus(firstMatch, {
        scale: 1.5,
        animation: {
          duration: 1000,
          easingFunction: 'easeInOutQuad'
        }
      });
    }
  }

  /**
   * Apply all filters
   */
  applyFilters() {
    // Filter edges by threshold
    let filteredEdges = this.allEdges.filter(edge => 
      edge.value >= this.filterState.threshold
    );

    // Apply best match only filter
    if (this.filterState.bestMatchOnly) {
      const bestMatches = new Map();
      
      filteredEdges.forEach(edge => {
        const currentBest = bestMatches.get(edge.from);
        if (!currentBest || edge.value > currentBest.value) {
          bestMatches.set(edge.from, edge);
        }
      });
      
      filteredEdges = Array.from(bestMatches.values());
    }

    // Get visible node IDs from filtered edges
    const visibleNodeIds = new Set();
    filteredEdges.forEach(edge => {
      visibleNodeIds.add(edge.from);
      visibleNodeIds.add(edge.to);
    });

    // Filter nodes by genre and visibility
    const filteredNodes = this.allNodes.filter(node => {
      // Input nodes are always visible if they have edges
      if (node.group === 'input') {
        return visibleNodeIds.has(node.id);
      }
      
      // Database nodes filtered by genre and visibility
      return visibleNodeIds.has(node.id) && 
             this.filterState.selectedGenres.has(node.group);
    });

    // Update DataSets
    this.edges.clear();
    this.edges.add(filteredEdges);
    
    this.nodes.clear();
    this.nodes.add(filteredNodes);

    console.log(`🔍 Filters applied: ${filteredNodes.length} nodes, ${filteredEdges.length} edges`);
    
    // Auto-fit to visible nodes with smooth animation
    this.autoFitToVisible();
  }

  /**
   * Auto-fit network to visible nodes
   */
  autoFitToVisible() {
    if (!this.network) return;
    
    setTimeout(() => {
      try {
        this.network.fit({
          animation: {
            duration: 1000,
            easingFunction: 'easeInOutQuad'
          }
        });
      } catch (e) {
        console.warn('Could not fit network view:', e);
      }
    }, 100); // Small delay to let DataSet update
  }

  /**
   * Reset all filters
   */
  resetFilters() {
    // Reset filter state
    this.filterState = {
      threshold: 0,
      bestMatchOnly: false,
      selectedGenres: new Set(this.genres),
      searchTerm: ''
    };

    // Reset UI controls
    document.getElementById('similarityThreshold').value = 0;
    document.getElementById('thresholdValue').textContent = '0%';
    document.getElementById('bestMatchOnly').checked = false;
    document.getElementById('networkSearch').value = '';

    // Reset genre checkboxes
    document.querySelectorAll('#genreFilters input[type="checkbox"]').forEach(checkbox => {
      checkbox.checked = true;
    });

    // Reset node and edge appearance
    this.nodes.forEach(node => {
      this.nodes.update({
        id: node.id,
        opacity: 1,
        font: { size: 14, color: '#333333' }
      });
    });

    this.edges.forEach(edge => {
      this.edges.update({
        id: edge.id,
        color: { opacity: 0.6 }
      });
    });

    // Reapply filters (will show all data)
    this.applyFilters();

    // Fit view
    this.fitView();
  }

  /**
   * Fit network to view
   */
  fitView() {
    if (this.network) {
      this.network.fit({
        animation: {
          duration: 1000,
          easingFunction: 'easeInOutQuad'
        }
      });
    }
  }

  /**
   * Show node details in a modal or tooltip
   */
  showNodeDetails(node) {
    // Get connected edges
    const connectedEdges = this.allEdges.filter(edge => 
      edge.from === node.id || edge.to === node.id
    );

    const details = `
      <div class="p-4">
        <h4 class="text-lg font-bold mb-2">${node.label}</h4>
        <p class="text-sm text-gray-600 mb-3">${node.title}</p>
        <div class="text-sm">
          <p><strong>Type:</strong> ${node.group === 'input' ? 'Input File' : 'Database Document'}</p>
          <p><strong>Connections:</strong> ${connectedEdges.length}</p>
        </div>
      </div>
    `;

    // You can enhance this with a proper modal
    console.log('Node details:', node);
  }
}

// Initialize global instance
window.interactiveNetwork = new InteractiveNetwork();
