/* Design studio.
 *
 * Port of the old React/react-konva builder page to plain Konva. Same feature
 * set: text and image layers, drag/transform, layer ordering, colour themes,
 * front/back tee preview, live pricing and add-to-cart. Config comes from the
 * server via the #builder-config JSON script tag, so the catalog stays in one
 * place (shop/catalog.py).
 */
(function () {
  "use strict";

  var configEl = document.getElementById("builder-config");
  if (!configEl || typeof Konva === "undefined") return;

  var CONFIG = JSON.parse(configEl.textContent);
  var $ = function (sel, root) {
    return (root || document).querySelector(sel);
  };
  var $$ = function (sel, root) {
    return Array.prototype.slice.call((root || document).querySelectorAll(sel));
  };

  /* ----------------------------------------------------------------- state */

  var prefill = CONFIG.prefill || {};
  var state = {
    materialId: prefill.materialId || "cotton",
    styleId: prefill.styleId || "regular",
    colorId: prefill.colorId || "black",
    size: CONFIG.defaultSize,
    quantity: 1,
    viewSide: "front",
    name: prefill.name || "Custom Dream Tee",
    notes: "",
    elements: [],
    selectedId: null,
    canvasWidth: 300,
    canvasHeight: 400,
    unitPrice: 0,
    nextId: 1
  };

  var images = {}; // element id -> HTMLImageElement
  var uploadedImage = null; // { url, naturalWidth, naturalHeight }

  function byId(id) {
    for (var i = 0; i < state.elements.length; i++) {
      if (state.elements[i].id === id) return state.elements[i];
    }
    return null;
  }

  function selected() {
    return state.selectedId ? byId(state.selectedId) : null;
  }

  function ordered() {
    return state.elements.slice().sort(function (a, b) {
      return a.zIndex - b.zIndex;
    });
  }

  /* ---------------------------------------------------------------- canvas */

  var stageHost = $("#design-stage");
  var stage = new Konva.Stage({
    container: stageHost,
    width: state.canvasWidth,
    height: state.canvasHeight
  });
  var layer = new Konva.Layer();
  stage.add(layer);

  var transformer = new Konva.Transformer({
    rotateEnabled: true,
    borderStroke: "#a855f7",
    anchorStroke: "#a855f7",
    anchorFill: "#0f172a",
    anchorSize: 8,
    keepRatio: false
  });
  layer.add(transformer);

  stage.on("click tap", function (evt) {
    if (evt.target === stage) select(null);
  });

  function renderCanvas() {
    // Wipe everything except the transformer, then rebuild in z-order.
    layer.getChildren().slice().forEach(function (node) {
      if (node !== transformer) node.destroy();
    });

    ordered().forEach(function (el) {
      var group = new Konva.Group({
        id: el.id,
        name: "element",
        x: el.x,
        y: el.y,
        rotation: el.rotation,
        draggable: true
      });

      if (el.type === "text") {
        group.add(
          new Konva.Text({
            text: el.content,
            fontSize: el.fontSize,
            fontFamily: el.fontFamily,
            fontStyle: fontStyleOf(el),
            textDecoration: el.textDecoration || "",
            fill: el.fill,
            align: el.textAlign,
            width: el.width,
            listening: false
          })
        );
      } else if (images[el.id]) {
        group.add(
          new Konva.Image({
            image: images[el.id],
            width: el.width,
            height: el.height,
            listening: false
          })
        );
      } else {
        // Placeholder while the bitmap decodes.
        group.add(
          new Konva.Rect({
            width: el.width,
            height: el.height,
            stroke: "#475569",
            dash: [4, 4],
            listening: false
          })
        );
      }

      group.on("click tap", function () {
        select(el.id);
      });
      group.on("dragend", function () {
        el.x = group.x();
        el.y = group.y();
      });
      group.on("transformend", function () {
        el.x = group.x();
        el.y = group.y();
        el.rotation = group.rotation();
        el.width = Math.max(10, group.width() * group.scaleX());
        el.height = Math.max(10, group.height() * group.scaleY());
        group.scaleX(1);
        group.scaleY(1);
        renderCanvas();
        renderInspector();
      });

      layer.add(group);
    });

    transformer.moveToTop();
    attachTransformer();
    layer.batchDraw();
  }

  function fontStyleOf(el) {
    // Konva takes weight and slant in one `fontStyle` string.
    var parts = [];
    if (el.fontStyle === "italic") parts.push("italic");
    if (el.fontWeight === "bold") parts.push("bold");
    return parts.length ? parts.join(" ") : "normal";
  }

  function attachTransformer() {
    var node = state.selectedId ? stage.findOne("#" + state.selectedId) : null;
    transformer.nodes(node ? [node] : []);
    transformer.getLayer().batchDraw();
  }

  function select(id) {
    state.selectedId = id;
    attachTransformer();
    renderInspector();
    renderLayers();
  }

  /* -------------------------------------------------------------- elements */

  function nextId(prefix) {
    return prefix + "-" + state.nextId++;
  }

  function maxZ() {
    return state.elements.reduce(function (max, el) {
      return Math.max(max, el.zIndex);
    }, -1);
  }

  function addText() {
    var el = {
      id: nextId("text"),
      type: "text",
      content: $("#text-content").value || "Your Text Here",
      x: state.canvasWidth / 2 - 50,
      y: state.canvasHeight / 2 - 20,
      width: 100,
      height: 40,
      rotation: 0,
      zIndex: maxZ() + 1,
      fontSize: Number($("#text-size").value) || 24,
      fontFamily: $("#text-font").value,
      fontWeight: "normal",
      fontStyle: "normal",
      textAlign: "center",
      fill: $("#text-color").value || "#000000",
      textDecoration: ""
    };
    state.elements.push(el);
    afterElementsChange(el.id);
  }

  function addImage() {
    if (!uploadedImage) return;

    var width = Number($("#image-width").value) || 150;
    var height = Number($("#image-height").value) || 150;
    var el = {
      id: nextId("image"),
      type: "image",
      imageUrl: uploadedImage.url,
      x: state.canvasWidth / 2 - width / 2,
      y: state.canvasHeight / 2 - height / 2,
      width: width,
      height: height,
      rotation: 0,
      zIndex: maxZ() + 1
    };
    state.elements.push(el);

    var img = new Image();
    img.onload = function () {
      images[el.id] = img;
      renderCanvas();
    };
    img.src = el.imageUrl;

    afterElementsChange(el.id);
  }

  function deleteElement(id) {
    state.elements = state.elements.filter(function (el) {
      return el.id !== id;
    });
    delete images[id];
    if (state.selectedId === id) state.selectedId = null;
    afterElementsChange(state.selectedId);
  }

  function bringToFront(id) {
    var el = byId(id);
    if (el) el.zIndex = maxZ() + 1;
    afterElementsChange(state.selectedId);
  }

  function sendToBack(id) {
    var el = byId(id);
    if (!el) return;
    var minZ = state.elements.reduce(function (min, e) {
      return Math.min(min, e.zIndex);
    }, 0);
    el.zIndex = minZ - 1;
    afterElementsChange(state.selectedId);
  }

  function updateSelected(changes) {
    var el = selected();
    if (!el) return;
    Object.keys(changes).forEach(function (key) {
      el[key] = changes[key];
    });
    renderCanvas();
    renderLayers();
  }

  function afterElementsChange(selectId) {
    state.selectedId = selectId || null;
    renderCanvas();
    renderLayers();
    renderInspector();
    refreshPrice();
  }

  /* ------------------------------------------------------------- inspector */

  function renderInspector() {
    var el = selected();
    var textPanel = $("#text-editor");
    var imagePanel = $("#image-editor");

    textPanel.hidden = !el || el.type !== "text";
    imagePanel.hidden = !el || el.type !== "image";

    if (el && el.type === "text") {
      $("#sel-text-content").value = el.content;
      $("#sel-text-font").value = el.fontFamily;
      $("#sel-text-size").value = el.fontSize;
      $("#sel-text-color").value = el.fill;
      $("#sel-text-color-hex").value = el.fill;
      toggleActive($("#sel-bold"), el.fontWeight === "bold");
      toggleActive($("#sel-italic"), el.fontStyle === "italic");
      toggleActive($("#sel-underline"), el.textDecoration === "underline");
      $$("[data-align]").forEach(function (button) {
        toggleActive(button, button.dataset.align === el.textAlign);
      });
    }

    if (el && el.type === "image") {
      $("#sel-image-width").value = Math.round(el.width);
      $("#sel-image-height").value = Math.round(el.height);
    }
  }

  function toggleActive(node, active) {
    if (node) node.classList.toggle("is-active", !!active);
  }

  function renderLayers() {
    var host = $("#layer-list");
    var count = $("#layer-count");
    if (count) count.textContent = state.elements.length;
    host.innerHTML = "";

    if (!state.elements.length) {
      var empty = document.createElement("p");
      empty.className = "muted tiny";
      empty.textContent = "No layers yet. Add text or an image.";
      host.appendChild(empty);
      return;
    }

    ordered()
      .reverse()
      .forEach(function (el) {
        var row = document.createElement("div");
        row.className = "layer-row" + (el.id === state.selectedId ? " is-active" : "");

        var label = document.createElement("button");
        label.type = "button";
        label.className = "layer-label";
        label.textContent =
          el.type === "text" ? el.content.substring(0, 18) || "Text" : "Image";
        label.addEventListener("click", function () {
          select(el.id);
        });

        var actions = document.createElement("div");
        actions.className = "layer-actions";
        actions.appendChild(iconButton("↑", "Bring to front", function () {
          bringToFront(el.id);
        }));
        actions.appendChild(iconButton("↓", "Send to back", function () {
          sendToBack(el.id);
        }));
        actions.appendChild(iconButton("✕", "Delete", function () {
          deleteElement(el.id);
        }, "danger"));

        row.appendChild(label);
        row.appendChild(actions);
        host.appendChild(row);
      });
  }

  function iconButton(glyph, title, handler, variant) {
    var button = document.createElement("button");
    button.type = "button";
    button.className = "icon-button" + (variant ? " " + variant : "");
    button.title = title;
    button.setAttribute("aria-label", title);
    button.textContent = glyph;
    button.addEventListener("click", handler);
    return button;
  }

  /* ----------------------------------------------------------------- preview */

  function renderTee() {
    var color = lookup(CONFIG.colors, state.colorId);
    var path = state.styleId === "longsleeve" ? CONFIG.teePaths.longsleeve : CONFIG.teePaths.regular;
    var svg =
      "<svg xmlns='http://www.w3.org/2000/svg' width='224' height='288' viewBox='0 0 224 288'>" +
      "<path d='" + path + "' fill='" + color.hex + "'/></svg>";
    $("#tee-silhouette").style.backgroundImage =
      'url("data:image/svg+xml,' + encodeURIComponent(svg) + '")';
  }

  function lookup(list, id) {
    for (var i = 0; i < list.length; i++) {
      if (list[i].id === id) return list[i];
    }
    return list[0];
  }

  function renderSummary() {
    var material = lookup(CONFIG.materials, state.materialId);
    var style = lookup(CONFIG.styles, state.styleId);
    var color = lookup(CONFIG.colors, state.colorId);

    $("#summary-build").textContent =
      material.label + " · " + style.label + " · " + color.label + " · Size " + state.size;
    $("#summary-elements").textContent =
      state.elements.length + " (" + complexity() + ")";
    $("#summary-quantity").textContent = state.quantity;
  }

  function complexity() {
    if (state.elements.length === 0) return "simple";
    if (state.elements.length === 1) return "medium";
    return "complex";
  }

  /* ------------------------------------------------------------------ price */

  function localUnitPrice() {
    // Same formula as shop/catalog.calculate_custom_price, for instant feedback
    // before the server responds.
    var material = lookup(CONFIG.materials, state.materialId);
    var style = lookup(CONFIG.styles, state.styleId);
    var base = CONFIG.basePrice;
    var price =
      (base + base * (material.costFactor - 1) + base * (style.costFactor - 1)) *
      (CONFIG.designMultipliers[complexity()] || 1);

    if (state.quantity >= 10) price *= 0.9;
    else if (state.quantity >= 5) price *= 0.95;

    return Math.round(price * 100) / 100;
  }

  function showPrice(unitPrice) {
    state.unitPrice = unitPrice;
    $("#price-unit").textContent = "$" + unitPrice.toFixed(2);
    $("#price-total").textContent = "$" + (unitPrice * state.quantity).toFixed(2);
  }

  var priceTimer = null;
  function refreshPrice() {
    showPrice(localUnitPrice());
    renderSummary();

    // Confirm against the server so the displayed price is the one it will charge.
    clearTimeout(priceTimer);
    priceTimer = setTimeout(function () {
      postJSON(CONFIG.urls.price, {
        materialId: state.materialId,
        styleId: state.styleId,
        quantity: state.quantity,
        elementCount: state.elements.length
      })
        .then(function (data) {
          if (data && data.unitPrice) showPrice(parseFloat(data.unitPrice));
        })
        .catch(function () {
          /* offline or blocked: the local estimate stands */
        });
    }, 250);
  }

  /* ------------------------------------------------------------------- save */

  function serializeDesign() {
    return {
      canvas: { width: state.canvasWidth, height: state.canvasHeight },
      viewSide: state.viewSide,
      elements: ordered().map(function (el) {
        var base = {
          id: el.id,
          type: el.type,
          x: round(el.x),
          y: round(el.y),
          width: round(el.width),
          height: round(el.height),
          rotation: round(el.rotation),
          zIndex: el.zIndex
        };
        if (el.type === "text") {
          base.content = el.content;
          base.fontSize = el.fontSize;
          base.fontFamily = el.fontFamily;
          base.fontWeight = el.fontWeight;
          base.fontStyle = el.fontStyle;
          base.textAlign = el.textAlign;
          base.fill = el.fill;
          base.textDecoration = el.textDecoration || "";
        } else {
          base.imageUrl = el.imageUrl;
        }
        return base;
      })
    };
  }

  function round(value) {
    return Math.round((value || 0) * 100) / 100;
  }

  function previewDataUrl() {
    try {
      select(null); // keep transformer handles out of the export
      return stage.toDataURL({ pixelRatio: 1 });
    } catch (err) {
      // Tainted canvas (remote image without CORS) — save without a preview.
      return null;
    }
  }

  function addToCart() {
    var button = $("#add-to-cart");
    button.disabled = true;
    button.textContent = "Adding…";

    postJSON(CONFIG.urls.save, {
      name: $("#tee-name").value || "Custom Dream Tee",
      materialId: state.materialId,
      styleId: state.styleId,
      colorId: state.colorId,
      size: state.size,
      quantity: state.quantity,
      viewSide: state.viewSide,
      notes: $("#design-notes").value || "",
      previewImage: previewDataUrl(),
      designData: serializeDesign()
    })
      .then(function (data) {
        if (data && data.success) {
          window.location.href = data.redirect || "/shop/cart/";
          return;
        }
        throw new Error((data && data.error) || "Failed to add to cart");
      })
      .catch(function (err) {
        button.disabled = false;
        button.textContent = "Add this tee to cart";
        setStatus(err.message || "Something went wrong. Please try again.", true);
      });
  }

  function setStatus(message, isError) {
    var node = $("#builder-status");
    node.textContent = message || "";
    node.hidden = !message;
    node.classList.toggle("is-error", !!isError);
  }

  function postJSON(url, payload) {
    return fetch(url, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        "X-CSRFToken": CONFIG.csrfToken
      },
      body: JSON.stringify(payload)
    }).then(function (response) {
      return response.json().catch(function () {
        return {};
      });
    });
  }

  /* --------------------------------------------------------------- bindings */

  function bindTabs() {
    $$("[data-tab]").forEach(function (button) {
      button.addEventListener("click", function () {
        var target = button.dataset.tab;
        $$("[data-tab]").forEach(function (other) {
          other.classList.toggle("is-active", other === button);
          other.setAttribute("aria-selected", other === button ? "true" : "false");
        });
        $$("[data-panel]").forEach(function (panel) {
          panel.hidden = panel.dataset.panel !== target;
        });
      });
    });
  }

  function bindOptionGroups() {
    $$("[data-option]").forEach(function (button) {
      button.addEventListener("click", function () {
        var key = button.dataset.option;
        var value = button.dataset.value;
        state[key] = value;

        $$('[data-option="' + key + '"]').forEach(function (other) {
          other.classList.toggle("is-active", other === button);
          other.setAttribute("aria-pressed", other === button ? "true" : "false");
        });

        if (key === "colorId" || key === "styleId") renderTee();
        refreshPrice();
      });
    });
  }

  function bindTeeSettings() {
    $("#tee-size").addEventListener("change", function (e) {
      state.size = e.target.value;
      refreshPrice();
    });

    $("#tee-quantity").addEventListener("input", function (e) {
      var value = Math.max(1, Math.min(CONFIG.maxQuantity, Number(e.target.value) || 1));
      e.target.value = value;
      state.quantity = value;
      refreshPrice();
    });

    $$("[data-side]").forEach(function (button) {
      button.addEventListener("click", function () {
        state.viewSide = button.dataset.side;
        $$("[data-side]").forEach(function (other) {
          other.classList.toggle("is-active", other === button);
        });
        renderTee();
      });
    });
  }

  function bindTextTools() {
    $("#add-text").addEventListener("click", addText);

    $("#sel-text-content").addEventListener("input", function (e) {
      updateSelected({ content: e.target.value });
    });
    $("#sel-text-font").addEventListener("change", function (e) {
      updateSelected({ fontFamily: e.target.value });
    });
    $("#sel-text-size").addEventListener("input", function (e) {
      var size = Math.max(8, Math.min(120, Number(e.target.value) || 24));
      updateSelected({ fontSize: size });
    });
    $("#sel-text-color").addEventListener("input", function (e) {
      $("#sel-text-color-hex").value = e.target.value;
      updateSelected({ fill: e.target.value });
    });
    $("#sel-text-color-hex").addEventListener("change", function (e) {
      var value = e.target.value.trim();
      if (!/^#[0-9a-f]{3,8}$/i.test(value)) return;
      $("#sel-text-color").value = value;
      updateSelected({ fill: value });
    });

    $("#sel-bold").addEventListener("click", function () {
      var el = selected();
      if (!el || el.type !== "text") return;
      updateSelected({ fontWeight: el.fontWeight === "bold" ? "normal" : "bold" });
      renderInspector();
    });
    $("#sel-italic").addEventListener("click", function () {
      var el = selected();
      if (!el || el.type !== "text") return;
      updateSelected({ fontStyle: el.fontStyle === "italic" ? "normal" : "italic" });
      renderInspector();
    });
    $("#sel-underline").addEventListener("click", function () {
      var el = selected();
      if (!el || el.type !== "text") return;
      updateSelected({
        textDecoration: el.textDecoration === "underline" ? "" : "underline"
      });
      renderInspector();
    });

    $$("[data-align]").forEach(function (button) {
      button.addEventListener("click", function () {
        updateSelected({ textAlign: button.dataset.align });
        renderInspector();
      });
    });

    $("#sel-text-delete").addEventListener("click", function () {
      if (state.selectedId) deleteElement(state.selectedId);
    });
  }

  function bindImageTools() {
    $("#add-image").addEventListener("click", addImage);

    $("#image-file").addEventListener("change", function (e) {
      var file = e.target.files && e.target.files[0];
      if (!file) return;

      var reader = new FileReader();
      reader.onload = function () {
        // Data URL rather than an object URL, so the export stays untainted and
        // the design can be re-rendered later from stored JSON.
        uploadedImage = { url: reader.result };
        var preview = $("#image-preview");
        preview.src = reader.result;
        preview.hidden = false;
        $("#add-image").disabled = false;
      };
      reader.readAsDataURL(file);
    });

    $("#sel-image-width").addEventListener("input", function (e) {
      updateSelected({ width: Math.max(20, Number(e.target.value) || 150) });
    });
    $("#sel-image-height").addEventListener("input", function (e) {
      updateSelected({ height: Math.max(20, Number(e.target.value) || 150) });
    });
    $("#sel-image-delete").addEventListener("click", function () {
      if (state.selectedId) deleteElement(state.selectedId);
    });
  }

  function bindThemes() {
    $$("[data-swatch]").forEach(function (button) {
      button.addEventListener("click", function () {
        var color = button.dataset.swatch;
        var el = selected();
        if (el && el.type === "text") {
          updateSelected({ fill: color });
          renderInspector();
        } else {
          // Nothing selected: prime the colour for the next text layer.
          $("#text-color").value = color;
        }
      });
    });
  }

  function bindCanvasSize() {
    $("#canvas-width").addEventListener("input", function (e) {
      var width = Math.max(200, Math.min(600, Number(e.target.value) || 300));
      state.canvasWidth = width;
      stage.width(width);
      stageHost.style.width = width + "px";
      renderCanvas();
    });
    $("#canvas-height").addEventListener("input", function (e) {
      var height = Math.max(200, Math.min(800, Number(e.target.value) || 400));
      state.canvasHeight = height;
      stage.height(height);
      stageHost.style.height = height + "px";
      renderCanvas();
    });
  }

  function bindKeyboard() {
    document.addEventListener("keydown", function (e) {
      if (!state.selectedId) return;
      var tag = (e.target.tagName || "").toLowerCase();
      if (tag === "input" || tag === "textarea" || tag === "select") return;

      if (e.key === "Delete" || e.key === "Backspace") {
        e.preventDefault();
        deleteElement(state.selectedId);
      } else if (e.key === "Escape") {
        select(null);
      }
    });
  }

  /* ------------------------------------------------------------------- init */

  bindTabs();
  bindOptionGroups();
  bindTeeSettings();
  bindTextTools();
  bindImageTools();
  bindThemes();
  bindCanvasSize();
  bindKeyboard();

  $("#add-to-cart").addEventListener("click", addToCart);

  stageHost.style.width = state.canvasWidth + "px";
  stageHost.style.height = state.canvasHeight + "px";

  renderTee();
  renderCanvas();
  renderLayers();
  renderInspector();
  refreshPrice();
  setStatus("");
})();
