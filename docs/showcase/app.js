/*
 * Ansible Multiplatform Lab · Escaparate técnico
 *
 * Mejora progresiva sin dependencias. Sin este script, todo el contenido sigue
 * visible: los tres sistemas, los ocho playbooks, las siete etapas y los
 * enlaces directos a los diagramas. El script solo añade:
 *   1. navegación compacta en pantallas estrechas;
 *   2. indicación de la sección visible en la navegación;
 *   3. selector de sistemas administrados;
 *   4. visor ampliado de diagramas con <dialog>;
 *   5. filtros del explorador de playbooks;
 *   6. recorrido por las etapas del flujo operativo.
 *
 * No realiza peticiones de red, no guarda datos en el navegador, no usa
 * temporizadores ni inserta HTML: solo crea nodos y asigna texto. Ningún
 * control inicia conexiones ni ejecuta comandos.
 */
(function () {
  'use strict';

  /* Utilidades ----------------------------------------------------------- */

  function one(selector, root) {
    return (root || document).querySelector(selector);
  }

  function all(selector, root) {
    return Array.prototype.slice.call((root || document).querySelectorAll(selector));
  }

  function textOf(node) {
    return node ? node.textContent.replace(/\s+/g, ' ').trim() : '';
  }

  function setPressed(button, pressed) {
    button.setAttribute('aria-pressed', pressed ? 'true' : 'false');
  }

  function createSpan(className, text) {
    var span = document.createElement('span');
    span.className = className;
    span.textContent = text;
    return span;
  }

  // Los espacios entre partes mantienen legible el nombre accesible del botón;
  // dentro de un contenedor grid o flex no ocupan espacio visual.
  function appendParts(parent, parts) {
    parts.forEach(function (part, index) {
      if (index > 0) {
        parent.appendChild(document.createTextNode(' '));
      }
      parent.appendChild(part);
    });
  }

  function copyAttribute(from, to, name) {
    var value = from.getAttribute(name);
    if (value === null) {
      to.removeAttribute(name);
    } else {
      to.setAttribute(name, value);
    }
  }

  // Elemento señalado por el fragmento de la URL, si existe.
  function hashTarget() {
    var id = window.location.hash.slice(1);
    if (!id) {
      return null;
    }
    try {
      id = decodeURIComponent(id);
    } catch (error) {
      return null;
    }
    return document.getElementById(id);
  }

  /* 1. Navegación compacta ----------------------------------------------- */

  function initNavigation() {
    var header = one('.site-header');
    var nav = one('[data-nav]');
    var toggle = one('[data-nav-toggle]');
    var list = toggle ? document.getElementById(toggle.getAttribute('aria-controls')) : null;
    if (!header || !nav || !toggle || !list || !window.matchMedia) {
      return;
    }

    // Debe coincidir con el punto de corte de styles.css (80em).
    var wide = window.matchMedia('(min-width: 80em)');

    function isOpen() {
      return toggle.getAttribute('aria-expanded') === 'true';
    }

    function setOpen(open) {
      nav.classList.toggle('is-open', open);
      toggle.setAttribute('aria-expanded', open ? 'true' : 'false');
    }

    function closeOnWide(event) {
      if (event.matches) {
        setOpen(false);
      }
    }

    toggle.addEventListener('click', function () {
      setOpen(!isOpen());
    });

    // Al elegir una sección, el menú se cierra y el navegador sigue el enlace.
    list.addEventListener('click', function (event) {
      if (event.target.closest('a')) {
        setOpen(false);
      }
    });

    nav.addEventListener('keydown', function (event) {
      if (event.key === 'Escape' && isOpen()) {
        setOpen(false);
        toggle.focus();
      }
    });

    nav.addEventListener('focusout', function (event) {
      if (isOpen() && event.relatedTarget && !nav.contains(event.relatedTarget)) {
        setOpen(false);
      }
    });

    document.addEventListener('click', function (event) {
      if (isOpen() && !nav.contains(event.target)) {
        setOpen(false);
      }
    });

    if (typeof wide.addEventListener === 'function') {
      wide.addEventListener('change', closeOnWide);
    } else {
      wide.addListener(closeOnWide);
    }

    toggle.hidden = false;
    header.classList.add('site-header--menu');
  }

  /* 2. Sección visible en la navegación ---------------------------------- */

  function initSectionHighlight() {
    if (!('IntersectionObserver' in window)) {
      return;
    }
    var linksById = Object.create(null);
    var targets = [];
    var current = null;

    all('.site-nav__list a[href^="#"]').forEach(function (link) {
      var section = document.getElementById(link.getAttribute('href').slice(1));
      if (section) {
        linksById[section.id] = link;
        targets.push(section);
      }
    });

    // La presentación principal no tiene enlace propio: al verla, no se marca ninguno.
    var hero = document.getElementById('inicio');
    if (hero) {
      targets.push(hero);
    }

    function mark(id) {
      if (id === current) {
        return;
      }
      if (current && linksById[current]) {
        linksById[current].removeAttribute('aria-current');
      }
      current = id;
      if (linksById[id]) {
        linksById[id].setAttribute('aria-current', 'true');
      }
    }

    // Franja estrecha a media altura de la ventana: marca la sección que la cruza.
    var observer = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (entry.isIntersecting) {
          mark(entry.target.id);
        }
      });
    }, { rootMargin: '-45% 0px -50% 0px' });

    targets.forEach(function (target) {
      observer.observe(target);
    });
  }

  /* 3. Selector de sistemas administrados -------------------------------- */

  function initPlatformSelector() {
    var links = all('a[data-platform-link]');
    var panels = all('[data-platform-panel]');
    var status = document.getElementById('platform-status');
    if (!links.length || !panels.length || !status) {
      return;
    }

    function panelFor(key) {
      return panels.filter(function (panel) {
        return panel.getAttribute('data-platform-panel') === key;
      })[0] || null;
    }

    // Cada enlace se convierte en un botón con estado; su contenido se conserva.
    // La selección solo muestra información documentada: no abre conexiones.
    var buttons = links.map(function (link) {
      var key = link.getAttribute('data-platform-link');
      var panel = panelFor(key);
      var button = document.createElement('button');
      button.type = 'button';
      button.className = link.className;
      button.setAttribute('data-platform-link', key);
      if (panel) {
        button.setAttribute('aria-controls', panel.id);
      }
      while (link.firstChild) {
        button.appendChild(link.firstChild);
      }
      link.parentNode.replaceChild(button, link);
      return button;
    });

    function select(key, announce) {
      var name = '';
      buttons.forEach(function (button) {
        var active = button.getAttribute('data-platform-link') === key;
        setPressed(button, active);
        if (active) {
          name = textOf(one('.node__name', button));
        }
      });
      panels.forEach(function (panel) {
        panel.hidden = panel.getAttribute('data-platform-panel') !== key;
      });
      if (announce) {
        status.textContent = 'Sistema seleccionado: ' + name + '.';
      }
    }

    buttons.forEach(function (button) {
      button.addEventListener('click', function () {
        select(button.getAttribute('data-platform-link'), true);
      });
    });

    var target = hashTarget();
    var initial = target && target.hasAttribute('data-platform-panel')
      ? target.getAttribute('data-platform-panel')
      : panels[0].getAttribute('data-platform-panel');
    select(initial, false);
  }

  /* 4. Visor ampliado de diagramas --------------------------------------- */

  function initDiagramViewer() {
    var dialog = document.getElementById('diagram-viewer');
    // Sin <dialog> nativo, los botones siguen ocultos y los enlaces directos bastan.
    if (!dialog || typeof dialog.showModal !== 'function') {
      return;
    }
    var title = document.getElementById('viewer-title');
    var description = document.getElementById('viewer-desc');
    var image = document.getElementById('viewer-img');
    var original = document.getElementById('viewer-link');
    var sizeToggle = one('[data-viewer-size]', dialog);
    var closeButton = one('[data-viewer-close]', dialog);
    var canvas = one('.viewer__canvas', dialog);
    if (!title || !description || !image || !original || !sizeToggle || !closeButton || !canvas) {
      return;
    }
    var opener = null;
    var pressedOnBackdrop = false;

    function setActualSize(actual) {
      dialog.classList.toggle('is-actual', actual);
      setPressed(sizeToggle, actual);
    }

    function openViewer(figure, trigger) {
      var thumbnail = one('img', figure);
      var link = one('a[href]', figure);
      copyAttribute(thumbnail, image, 'width');
      copyAttribute(thumbnail, image, 'height');
      copyAttribute(thumbnail, image, 'src');
      copyAttribute(thumbnail, image, 'alt');
      title.textContent = textOf(one('h3', figure));
      description.textContent = textOf(one('[data-diagram-desc]', figure));
      original.setAttribute('href', link ? link.getAttribute('href') : thumbnail.getAttribute('src'));
      setActualSize(false);
      opener = trigger;
      dialog.showModal();
      canvas.scrollTop = 0;
      canvas.scrollLeft = 0;
    }

    all('[data-diagram]').forEach(function (figure) {
      var button = one('[data-diagram-open]', figure);
      if (!button || !one('img', figure)) {
        return;
      }
      button.addEventListener('click', function () {
        openViewer(figure, button);
      });
      button.hidden = false;
    });

    sizeToggle.addEventListener('click', function () {
      setActualSize(!dialog.classList.contains('is-actual'));
    });

    closeButton.addEventListener('click', function () {
      dialog.close();
    });

    // Un clic que empieza y termina en el fondo, fuera del contenido, cierra el visor.
    dialog.addEventListener('pointerdown', function (event) {
      pressedOnBackdrop = event.target === dialog;
    });

    dialog.addEventListener('click', function (event) {
      if (pressedOnBackdrop && event.target === dialog) {
        dialog.close();
      }
      pressedOnBackdrop = false;
    });

    // Escape cierra el diálogo de forma nativa; el foco vuelve al botón de origen.
    dialog.addEventListener('close', function () {
      if (opener && document.contains(opener)) {
        opener.focus();
      }
      opener = null;
    });
  }

  /* 5. Explorador de playbooks ------------------------------------------- */

  function initPlaybookExplorer() {
    var toolbar = one('[data-explorer-toolbar]');
    var list = document.getElementById('playbook-list');
    var counter = document.getElementById('playbook-count');
    var empty = document.getElementById('playbook-empty');
    if (!toolbar || !list || !counter || !empty) {
      return;
    }
    var buttons = all('[data-filter]', toolbar);
    var items = all('[data-tags]', list);
    if (!buttons.length || !items.length) {
      return;
    }

    // Las categorías no son excluyentes: un playbook puede pertenecer a varias.
    function matches(item, filter) {
      return filter === 'todos' || item.getAttribute('data-tags').split(/\s+/).indexOf(filter) !== -1;
    }

    function apply(filter) {
      var visible = 0;
      items.forEach(function (item) {
        var shown = matches(item, filter);
        item.hidden = !shown;
        if (shown) {
          visible += 1;
        }
      });
      buttons.forEach(function (button) {
        setPressed(button, button.getAttribute('data-filter') === filter);
      });
      empty.hidden = visible > 0;
      counter.textContent = 'Mostrando ' + visible + ' de ' + items.length + ' playbooks';
    }

    // Los recuentos se calculan a partir de las categorías declaradas en el HTML.
    buttons.forEach(function (button) {
      var filter = button.getAttribute('data-filter');
      var count = items.filter(function (item) {
        return matches(item, filter);
      }).length;
      button.appendChild(document.createTextNode(' '));
      button.appendChild(createSpan('filter__count', String(count)));
      button.setAttribute('aria-controls', list.id);
      button.addEventListener('click', function () {
        apply(filter);
      });
    });

    apply('todos');
    toolbar.hidden = false;
  }

  /* 6. Flujo operativo por etapas ---------------------------------------- */

  function initAutomationFlow() {
    var flow = one('.flow');
    var nav = one('[data-flow-nav]');
    var pager = one('[data-flow-pager]');
    var status = document.getElementById('flow-status');
    var stages = all('[data-stage]');
    var prev = pager ? one('[data-flow-prev]', pager) : null;
    var next = pager ? one('[data-flow-next]', pager) : null;
    if (!flow || !nav || !status || !prev || !next || !stages.length) {
      return;
    }
    var current = 0;
    var list = document.createElement('ol');
    list.className = 'flow__steps';
    list.setAttribute('aria-label', 'Etapas del flujo operativo');

    // Los pasos se generan a partir de las etapas del HTML: título y responsables.
    var buttons = stages.map(function (stage, index) {
      var item = document.createElement('li');
      var button = document.createElement('button');
      var number = String(index + 1);
      button.type = 'button';
      button.className = 'flow__step';
      button.setAttribute('aria-controls', stage.id);
      appendParts(button, [
        createSpan('flow__step-num', number.length < 2 ? '0' + number : number),
        createSpan('flow__step-label', textOf(one('h3', stage))),
        createSpan('flow__step-owner', all('.owner', stage).map(textOf).join(' · '))
      ]);
      button.addEventListener('click', function () {
        select(index, true);
      });
      item.appendChild(button);
      list.appendChild(item);
      return button;
    });

    function select(index, announce) {
      current = index;
      stages.forEach(function (stage, i) {
        stage.hidden = i !== index;
      });
      buttons.forEach(function (button, i) {
        setPressed(button, i === index);
      });
      prev.disabled = index === 0;
      next.disabled = index === stages.length - 1;
      if (announce) {
        status.textContent = 'Etapa ' + (index + 1) + ' de ' + stages.length + ': ' +
          textOf(one('h3', stages[index])) + '.';
      }
    }

    // Si el botón pulsado queda desactivado en un extremo, el foco pasa al otro.
    prev.addEventListener('click', function () {
      if (current > 0) {
        select(current - 1, true);
      }
      if (prev.disabled) {
        next.focus();
      }
    });

    next.addEventListener('click', function () {
      if (current < stages.length - 1) {
        select(current + 1, true);
      }
      if (next.disabled) {
        prev.focus();
      }
    });

    nav.appendChild(list);
    var initial = stages.indexOf(hashTarget());
    select(initial > -1 ? initial : 0, false);
    nav.hidden = false;
    pager.hidden = false;
    flow.classList.add('flow--interactive');
  }

  initNavigation();
  initSectionHighlight();
  initPlatformSelector();
  initDiagramViewer();
  initPlaybookExplorer();
  initAutomationFlow();
}());
