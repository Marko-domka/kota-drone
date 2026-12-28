(function () {
  var form = document.getElementById('avisame');
  var d = JSON.parse(document.getElementById('avisame-datos').textContent);
  var estado = form.querySelector('.avisame-estado');
  var boton = form.querySelector('button');
  function decir(texto, clase) {
    estado.textContent = texto;
    estado.className = 'avisame-estado ' + clase;
  }
  form.addEventListener('submit', function (e) {
    e.preventDefault();
    var campo = form.elements.email;
    campo.value = campo.value.trim();
    if (!/^[^@\s]+@[^@\s]+\.[^@\s.]{2,}$/.test(campo.value)) {
      decir(d.mal, 'mal');
      campo.focus();
      return;
    }
    function listo() {
      form.classList.add('hecho');
      decir(d.ok, 'ok');
    }
    // Campo que una persona no ve: si viene relleno, es un robot.
    if (form.elements.web.value) return listo();
    boton.disabled = true;
    decir(d.enviando, '');
    fetch(d.url + '/rest/v1/rpc/join_waitlist', {
      method: 'POST',
      headers: { apikey: d.clave, 'Content-Type': 'application/json' },
      body: JSON.stringify({ p_email: campo.value, p_lang: d.idioma, p_privacy_version: d.version }),
    }).then(function (r) {
      if (r.ok) return listo();
      return r.json().then(function (j) {
        decir(j.message === 'correo_no_valido' ? d.mal : d.error, 'mal');
      });
    }).catch(function () {
      decir(d.error, 'mal');
    }).then(function () {
      boton.disabled = false;
    });
  });
})();
