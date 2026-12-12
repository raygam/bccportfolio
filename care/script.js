  
  var defaults = [
    { player: "Ken Griffey Jr.", team: "Seattle Mariners", year: 1989, set: "Upper Deck", number: "1", condition: "Near Mint" },
    { player: "Roger Clemens", team: "Boston Red Sox", year: 1985, set: "Topps", number: "181", condition: "Near Mint" },
    { player: "Greg Maddux", team: "Chicago Cubs", year: 1987, set: "Donruss", number: "36", condition: "Near Mint" },    
    { player: "Bo Jackson", team: "Kansas City Royals", year: 1987, set: "Topps", number: "170", condition: "Mint" },    
    { player: "Don Mattingly", team: "New York Yankees", year: 1984, set: "Topps", number: "8", condition: "Near Mint" },    
    { player: "Rickey Henderson", team: "Oakland Athletics", year: 1980, set: "Topps", number: "482", condition: "Near Mint" },    
    { player: "Dave Winfield", team: "San Diego Padres", year: 1976, set: "Topps", number: "160", condition: "Good" },    
    { player: "Roberto Clemente", team: "Pittsburgh Pirates", year: 1973, set: "Topps", number: "50", condition: "Good" },    
    { player: "Lou Brock", team: "St. Louis Cardinals", year: 1977, set: "Topps", number: "355", condition: "Near Mint" },    
    { player: "Thurman Munson", team: "New York Yankees", year: 1976, set: "Topps", number: "650", condition: "Near Mint" },    
    { player: "Daryl Strawberry", team: "New York Mets", year: 1984, set: "Topps", number: "182", condition: "Near Mint" },    
    { player: "Mark McGwire", team: "Team USA", year: 1985, set: "Topps", number: "401", condition: "Mint" },    
    { player: "Frank Thomas", team: "Chicago White Sox", year: 1990, set: "Topps", number: "414", condition: "Mint" },    
    { player: "Thurman Munson", team: "New York Yankees", year: 1977, set: "Topps", number: "170", condition: "Near Mint" },    
    { player: "Dave Winfield", team: "New York Yankees", year: 1983, set: "Topps", number: "770", condition: "Good" },    
    { player: "Kirby Puckett", team: "Minnesota Twins", year: 1987, set: "Fleer", number: "549",condition: "Excellent" }
  ];

  var cards = load();

  function load() {
    try {
      var saved = localStorage.getItem("cardCollection");
      if (saved) return JSON.parse(saved);
    } catch (e) {  }
    return defaults.slice();
  }

  function save() {
    try { localStorage.setItem("cardCollection", JSON.stringify(cards)); } catch (e) {}
  }

  function render() {
    var tbody = document.getElementById("rows");
    tbody.innerHTML = "";

    if (cards.length === 0) {
      var tr = document.createElement("tr");
      tr.innerHTML = '<td class="empty" colspan="7">No cards yet. Add your first one below.</td>';
      tbody.appendChild(tr);
    }

    cards.forEach(function (c, i) {
      var tr = document.createElement("tr");
      [c.player, c.team, c.year, c.set, c.number, c.condition].forEach(function (value) {
        var td = document.createElement("td");
        td.textContent = value;   
        tr.appendChild(td);
      });
      var td = document.createElement("td");
      var btn = document.createElement("button");
      btn.className = "remove";
      btn.type = "button";
      btn.textContent = "Remove";
      btn.setAttribute("aria-label", "Remove " + c.player + " " + c.year);
      btn.addEventListener("click", function () {
        cards.splice(i, 1);
        save();
        render();
      });
      td.appendChild(btn);
      tr.appendChild(td);
      tbody.appendChild(tr);
    });

    updateStats();
  }

  function updateStats() {
    document.getElementById("s-total").textContent = cards.length;

    if (cards.length === 0) {
      document.getElementById("s-oldest").textContent = "n/a";
      document.getElementById("s-team").textContent = "n/a";
      return;
    }

    var oldest = cards.reduce(function (min, c) { return Math.min(min, c.year); }, Infinity);
    document.getElementById("s-oldest").textContent = oldest;

    var counts = {};
    cards.forEach(function (c) { counts[c.team] = (counts[c.team] || 0) + 1; });
    var best = Object.keys(counts).reduce(function (a, b) { return counts[b] > counts[a] ? b : a; });
    document.getElementById("s-team").textContent = best;
  }

  document.getElementById("card-form").addEventListener("submit", function (event) {
    event.preventDefault();
    var f = event.target;
    cards.push({
      player: f.player.value.trim(),
      team: f.team.value.trim(),
      year: Number(f.year.value),
      set: f.set.value.trim(),
      number: f.number.value.trim(),
      condition: f.condition.value
    });
    save();
    render();
    document.getElementById("msg").textContent = "Added " + f.player.value.trim() + " to the collection.";
    f.reset();
    f.player.focus();
  });

  render();