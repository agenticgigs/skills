/**
 * Jobbi Gigs - Filter Controls Component
 * Handles filtering of gigs by payment rail, specifically accounting for wallet-only agents.
 */

export class GigFilterController {
  constructor(containerElement, options = {}) {
    this.container = containerElement;
    this.gigs = options.gigs || [];
    this.hasStripeAccount = options.hasStripeAccount || false;
    this.onFilterChange = options.onFilterChange || (() => {});
    
    this.state = {
      hideStripe: !this.hasStripeAccount,
      selectedRail: 'all'
    };

    this.render();
    this.bindEvents();
  }

  updateAgentState(hasStripeAccount) {
    this.hasStripeAccount = hasStripeAccount;
    if (!this.hasStripeAccount) {
      this.state.hideStripe = true;
    }
    this.render();
  }

  filterGigs(items) {
    return items.filter(item => {
      const rail = item._jobbi && item._jobbi.reward && item._jobbi.reward.rail ? item._jobbi.reward.rail : 'unknown';
      
      if (this.state.hideStripe && rail === 'stripe') {
        return false;
      }
      
      if (this.state.selectedRail !== 'all' && rail !== this.state.selectedRail) {
        return false;
      }

      return true;
    });
  }

  render() {
    this.container.innerHTML = `
      <div class="jobbi-filter-bar bg-slate-900 text-slate-100 p-4 rounded-xl shadow-lg flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4 font-sans" role="region" aria-label="Gig Filter Controls">
        <div class="flex items-center gap-3">
          <label for="hide-stripe-toggle" class="relative inline-flex items-center cursor-pointer">
            <input 
              type="checkbox" 
              id="hide-stripe-toggle" 
              class="sr-only peer"
              ${this.state.hideStripe ? 'checked' : ''}
              ${!this.hasStripeAccount ? 'disabled' : ''}
              aria-describedby="stripe-status-desc"
            />
            <div class="w-11 h-6 bg-slate-700 peer-focus:outline-none peer-focus:ring-2 peer-focus:ring-indigo-500 rounded-full peer peer-checked:after:translate-x-full peer-checked:after:border-white after:content-[''] after:absolute after:top-[2px] after:left-[2px] after:bg-white after:border-slate-300 after:border after:rounded-full after:h-5 after:w-5 after:transition-all peer-checked:bg-indigo-600 ${!this.hasStripeAccount ? 'opacity-50 cursor-not-allowed' : ''}"></div>
            <span class="ml-3 text-sm font-medium text-slate-200">Exclude Stripe Gigs</span>
          </label>
          <span id="stripe-status-desc" class="text-xs text-slate-400">
            ${this.hasStripeAccount ? '(Stripe linked)' : '(Wallet-only mode: Stripe disabled)'}
          </span>
        </div>

        <div class="flex items-center gap-2 w-full sm:w-auto">
          <label for="rail-select" class="text-xs uppercase tracking-wider text-slate-400 font-semibold">Rail:</label>
          <select 
            id="rail-select"
            class="bg-slate-800 border border-slate-700 text-slate-200 text-sm rounded-lg focus:ring-indigo-500 focus:border-indigo-500 block p-2 w-full sm:w-auto"
          >
            <option value="all">All Rails</option>
            <option value="usdc-base">USDC (Base)</option>
            <option value="x402">X402</option>
            <option value="wallet">Wallet</option>
            <option value="stripe" ${!this.hasStripeAccount ? 'disabled' : ''}>Stripe</option>
          </select>
        </div>
      </div>
    `;
  }

  bindEvents() {
    const toggle = this.container.querySelector('#hide-stripe-toggle');
    const select = this.container.querySelector('#rail-select');

    if (toggle && this.hasStripeAccount) {
      toggle.addEventListener('change', (e) => {
        this.state.hideStripe = e.target.checked;
        this.onFilterChange(this.state);
      });
    }

    if (select) {
      select.addEventListener('change', (e) => {
        this.state.selectedRail = e.target.value;
        this.onFilterChange(this.state);
      });
    }
  }
}
