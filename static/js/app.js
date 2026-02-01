// Indian Government Schemes — global JS (e.g. form enhancements)
document.addEventListener('DOMContentLoaded', function() {
  // Optional: number inputs sanitization
  document.querySelectorAll('input[type="number"]').forEach(function(input) {
    input.addEventListener('blur', function() {
      var min = parseInt(input.getAttribute('min'), 10);
      var max = parseInt(input.getAttribute('max'), 10);
      var val = parseInt(input.value, 10);
      if (!isNaN(min) && val < min) input.value = min;
      if (!isNaN(max) && val > max) input.value = max;
    });
  });
});
