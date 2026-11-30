// The replay stepper. Without this file the replay is a plain list of seven steps.
// With it, one step shows at a time and the lanes mark where the change is. It moves only on a press.
(function () {
  var box = document.querySelector("[data-replay]");
  if (!box) return;
  document.documentElement.classList.add("js");
  var items = box.querySelectorAll(".steps > li");
  var cells = box.querySelectorAll(".cell");
  var names = box.querySelectorAll("[data-go]");
  var back = document.querySelector("[data-replay-back]");
  var next = document.querySelector("[data-replay-next]");
  var count = document.querySelector("[data-replay-count]");
  var last = items.length - 1;
  var step = Math.min(last, parseInt(box.getAttribute("data-start"), 10) || 0);

  function show(n) {
    step = Math.max(0, Math.min(last, n));
    items.forEach(function (li, k) { li.classList.toggle("now", k === step); });
    cells.forEach(function (c) {
      var k = +c.getAttribute("data-k");
      c.classList.toggle("now", k === step);
      c.classList.toggle("on", k < step);
    });
    names.forEach(function (b, k) {
      if (k === step) b.setAttribute("aria-current", "step"); else b.removeAttribute("aria-current");
    });
    // On a narrow screen the lanes scroll sideways; keep the current step in view.
    var lanes = box.querySelector(".lanes"), cur = box.querySelector(".cell.now");
    if (lanes && cur && lanes.scrollWidth > lanes.clientWidth) {
      lanes.scrollLeft = cur.offsetLeft - lanes.clientWidth / 2 + cur.offsetWidth / 2;
    }
    back.disabled = step === 0;
    next.disabled = step === last;
    count.textContent = "Step " + (step + 1) + " of " + items.length;
  }

  back.addEventListener("click", function () { show(step - 1); });
  next.addEventListener("click", function () { show(step + 1); });
  names.forEach(function (b) {
    b.addEventListener("click", function () { show(+b.getAttribute("data-go")); });
  });
  show(step);
})();
