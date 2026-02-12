"use client";

import { useEffect, useRef, useState } from "react";
import {
  Stage,
  Layer,
  Rect,
  Image as KonvaImage,
  Text as KonvaText,
  Group,
  Transformer
} from "react-konva";
import {
  MATERIALS,
  STYLES,
  COLORS,
  SIZES,
  calculateCustomPrice,
  MaterialId,
  StyleId,
  ColorId
} from "@/data/catalog";
import { useCartStore } from "@/state/cart-store";
import {
  Type,
  Image as ImageIcon,
  Palette,
  Layers,
  Move,
  RotateCw,
  Maximize2,
  Minus,
  Plus,
  Bold,
  Italic,
  Underline,
  AlignLeft,
  AlignCenter,
  AlignRight
} from "lucide-react";

// Design element types
type DesignElement = {
  id: string;
  type: "text" | "image";
  x: number;
  y: number;
  width: number;
  height: number;
  rotation: number;
  zIndex: number;
};

type TextElement = DesignElement & {
  type: "text";
  content: string;
  fontSize: number;
  fontFamily: string;
  fontWeight: string;
  fontStyle: string;
  textAlign: "left" | "center" | "right";
  fill: string;
  textDecoration?: string;
};

type ImageElement = DesignElement & {
  type: "image";
  imageUrl: string;
  image: HTMLImageElement | null;
};

// Color themes
const COLOR_THEMES = [
  {
    name: "Classic",
    colors: ["#000000", "#FFFFFF", "#FF0000", "#0000FF", "#FFFF00"]
  },
  {
    name: "Pastel",
    colors: ["#FFB6C1", "#E6E6FA", "#B0E0E6", "#F0E68C", "#FFA07A"]
  },
  {
    name: "Vibrant",
    colors: ["#FF1493", "#00CED1", "#FFD700", "#FF4500", "#9370DB"]
  },
  {
    name: "Monochrome",
    colors: ["#000000", "#333333", "#666666", "#999999", "#CCCCCC"]
  },
  {
    name: "Nature",
    colors: ["#228B22", "#8B4513", "#FFD700", "#87CEEB", "#FF6347"]
  }
];

// Font families
const FONT_FAMILIES = [
  { name: "Arial", value: "Arial, sans-serif" },
  { name: "Helvetica", value: "Helvetica, sans-serif" },
  { name: "Times New Roman", value: "Times New Roman, serif" },
  { name: "Georgia", value: "Georgia, serif" },
  { name: "Courier New", value: "Courier New, monospace" },
  { name: "Verdana", value: "Verdana, sans-serif" },
  { name: "Impact", value: "Impact, sans-serif" },
  { name: "Comic Sans", value: "Comic Sans MS, cursive" },
  { name: "Roboto", value: "Roboto, sans-serif" },
  { name: "Open Sans", value: "Open Sans, sans-serif" }
];

export default function BuilderPage() {
  const [materialId, setMaterialId] = useState<MaterialId>("cotton");
  const [styleId, setStyleId] = useState<StyleId>("regular");
  const [colorId, setColorId] = useState<ColorId>("black");
  const [size, setSize] = useState<string>("M");
  const [quantity, setQuantity] = useState<number>(1);
  const [viewSide, setViewSide] = useState<"front" | "back">("front");
  const [designNotes, setDesignNotes] = useState("");
  const [referenceSampleUrl, setReferenceSampleUrl] = useState<string | null>(null);

  // Design Studio State
  const [elements, setElements] = useState<(TextElement | ImageElement)[]>([]);
  const [selectedElementId, setSelectedElementId] = useState<string | null>(null);
  const [activeTab, setActiveTab] = useState<"design" | "tee">("design");
  
  // Text editor state
  const [textContent, setTextContent] = useState("Your Text Here");
  const [textFontSize, setTextFontSize] = useState(24);
  const [textFontFamily, setTextFontFamily] = useState("Arial, sans-serif");
  const [textFontWeight, setTextFontWeight] = useState("normal");
  const [textFontStyle, setTextFontStyle] = useState("normal");
  const [textAlign, setTextAlign] = useState<"left" | "center" | "right">("center");
  const [textColor, setTextColor] = useState("#000000");
  const [textDecoration, setTextDecoration] = useState<string>("");
  
  // Image upload state
  const [uploadedImageUrl, setUploadedImageUrl] = useState<string | null>(null);
  const [imageWidth, setImageWidth] = useState(150);
  const [imageHeight, setImageHeight] = useState(150);
  
  // Canvas dimensions
  const [canvasWidth, setCanvasWidth] = useState(300);
  const [canvasHeight, setCanvasHeight] = useState(400);
  
  // Konva refs
  const stageRef = useRef<any>(null);
  const transformerRef = useRef<any>(null);
  const imageRefs = useRef<Map<string, HTMLImageElement>>(new Map());

  // Load images for image elements
  useEffect(() => {
    elements.forEach((el) => {
      if (el.type === "image" && el.imageUrl && !imageRefs.current.has(el.id)) {
        const img = new window.Image();
        img.crossOrigin = "anonymous";
        img.src = el.imageUrl;
        img.onload = () => {
          imageRefs.current.set(el.id, img);
          setElements((prev) =>
            prev.map((e) => (e.id === el.id ? { ...e, image: img } : e))
          );
        };
      }
    });
  }, [elements]);

  // Update transformer when selection changes
  useEffect(() => {
    if (transformerRef.current && selectedElementId) {
      const selectedNode = stageRef.current
        ?.getStage()
        ?.findOne(`#${selectedElementId}`);
      if (selectedNode) {
        transformerRef.current.nodes([selectedNode]);
        transformerRef.current.getLayer()?.batchDraw();
      }
    } else if (transformerRef.current) {
      transformerRef.current.nodes([]);
      transformerRef.current.getLayer()?.batchDraw();
    }
  }, [selectedElementId]);

  const addItem = useCartStore((s) => s.addItem);

  const designComplexity: "simple" | "medium" | "complex" =
    elements.length === 0
      ? "simple"
      : elements.length === 1
      ? "medium"
      : "complex";

  const unitPrice = calculateCustomPrice({
    materialId,
    styleId,
    designComplexity,
    quantity
  });

  const color = COLORS.find((c) => c.id === colorId)!;
  const material = MATERIALS.find((m) => m.id === materialId)!;
  const style = STYLES.find((s) => s.id === styleId)!;

  const isLongSleeve = styleId === "longsleeve";

  // Design Studio Functions
  const addTextElement = () => {
    const newElement: TextElement = {
      id: `text-${Date.now()}`,
      type: "text",
      content: textContent,
      x: canvasWidth / 2 - 50,
      y: canvasHeight / 2 - 20,
      width: 100,
      height: 40,
      rotation: 0,
      zIndex: elements.length,
      fontSize: textFontSize,
      fontFamily: textFontFamily,
      fontWeight: textFontWeight,
      fontStyle: textFontStyle,
      textAlign: textAlign,
      fill: textColor,
      textDecoration: textDecoration
    };
    setElements([...elements, newElement]);
    setSelectedElementId(newElement.id);
  };

  const addImageElement = () => {
    if (!uploadedImageUrl) return;
    const newElement: ImageElement = {
      id: `image-${Date.now()}`,
      type: "image",
      imageUrl: uploadedImageUrl,
      image: null,
      x: canvasWidth / 2 - imageWidth / 2,
      y: canvasHeight / 2 - imageHeight / 2,
      width: imageWidth,
      height: imageHeight,
      rotation: 0,
      zIndex: elements.length
    };
    setElements([...elements, newElement]);
    setSelectedElementId(newElement.id);
  };

  const updateElement = (id: string, updates: Partial<DesignElement>) => {
    setElements((prev) =>
      prev.map((el) => {
        if (el.id === id) {
          return { ...el, ...updates } as TextElement | ImageElement;
        }
        return el;
      })
    );
  };

  const updateTextElement = (id: string, updates: Partial<TextElement>) => {
    setElements((prev) =>
      prev.map((el) => {
        if (el.id === id && el.type === "text") {
          return { ...el, ...updates } as TextElement;
        }
        return el;
      })
    );
  };

  const deleteElement = (id: string) => {
    setElements((prev) => prev.filter((el) => el.id !== id));
    if (selectedElementId === id) setSelectedElementId(null);
  };

  const bringToFront = (id: string) => {
    setElements((prev) => {
      const maxZ = Math.max(...prev.map((e) => e.zIndex), -1);
      return prev.map((el) =>
        el.id === id ? { ...el, zIndex: maxZ + 1 } : el
      );
    });
  };

  const sendToBack = (id: string) => {
    setElements((prev) => {
      const minZ = Math.min(...prev.map((e) => e.zIndex), 0);
      return prev.map((el) =>
        el.id === id ? { ...el, zIndex: minZ - 1 } : el
      );
    });
  };

  const handleAdd = () => {
    addItem({
      id: `custom-${materialId}-${styleId}-${colorId}-${Date.now()}`,
      type: "custom",
      name: "Custom Dream Tee",
      thumbnailColor: color.hex,
      size,
      quantity,
      unitPrice
    });
  };

  const selectedElement = elements.find((el) => el.id === selectedElementId);

  return (
    <div className="space-y-6">
      <header className="space-y-2">
        <h1 className="text-2xl font-semibold text-slate-50">
          Professional Design Studio
        </h1>
        <p className="text-sm text-slate-400 max-w-xl">
          Design your tee like a pro. Full control over typography, images, colors,
          and layout. Build exactly what you envision.
        </p>
      </header>

      {/* Tab Navigation */}
      <div className="flex gap-2 border-b border-slate-800">
        <button
          onClick={() => setActiveTab("design")}
          className={`px-4 py-2 text-sm font-semibold transition ${
            activeTab === "design"
              ? "text-brand-300 border-b-2 border-brand-400"
              : "text-slate-400 hover:text-slate-200"
          }`}
        >
          Design Studio
        </button>
        <button
          onClick={() => setActiveTab("tee")}
          className={`px-4 py-2 text-sm font-semibold transition ${
            activeTab === "tee"
              ? "text-brand-300 border-b-2 border-brand-400"
              : "text-slate-400 hover:text-slate-200"
          }`}
        >
          Tee Settings
        </button>
      </div>

      <div className="grid lg:grid-cols-[350px_1fr_350px] gap-6">
        {/* Left Panel - Design Tools */}
        <section className="space-y-4">
          {activeTab === "design" ? (
            <>
              {/* Add Elements */}
              <div className="glass rounded-2xl p-4 space-y-3">
                <p className="text-xs font-semibold text-slate-100 flex items-center gap-2">
                  <Plus size={16} />
                  Add Elements
                </p>
                <div className="space-y-2">
                  <button
                    onClick={addTextElement}
                    className="w-full flex items-center gap-2 rounded-lg border border-slate-800 bg-slate-950 px-3 py-2 text-xs text-slate-200 hover:bg-slate-900 transition"
                  >
                    <Type size={16} />
                    Add Text
                  </button>
                  <button
                    onClick={addImageElement}
                    disabled={!uploadedImageUrl}
                    className="w-full flex items-center gap-2 rounded-lg border border-slate-800 bg-slate-950 px-3 py-2 text-xs text-slate-200 hover:bg-slate-900 transition disabled:opacity-40 disabled:cursor-not-allowed"
                  >
                    <ImageIcon size={16} />
                    Add Image
                  </button>
                </div>
              </div>

              {/* Text Editor */}
              {selectedElement?.type === "text" && (
                <div className="glass rounded-2xl p-4 space-y-4">
                  <p className="text-xs font-semibold text-slate-100">Text Editor</p>
                  
                  <div className="space-y-2">
                    <label className="text-[11px] text-slate-400">Content</label>
                    <input
                      type="text"
                      value={(selectedElement as TextElement).content}
                      onChange={(e) =>
                        updateTextElement(selectedElement.id, {
                          content: e.target.value
                        })
                      }
                      className="w-full rounded-lg border border-slate-800 bg-slate-950 px-2 py-1.5 text-xs text-slate-100 outline-none focus:border-brand-400"
                    />
                  </div>

                  <div className="grid grid-cols-2 gap-2">
                    <div className="space-y-1">
                      <label className="text-[11px] text-slate-400">Font Family</label>
                      <select
                        value={textFontFamily}
                        onChange={(e) => {
                          setTextFontFamily(e.target.value);
                          updateTextElement(selectedElement.id, {
                            fontFamily: e.target.value
                          });
                        }}
                        className="w-full rounded-lg border border-slate-800 bg-slate-950 px-2 py-1.5 text-xs text-slate-100 outline-none focus:border-brand-400"
                      >
                        {FONT_FAMILIES.map((font) => (
                          <option key={font.value} value={font.value}>
                            {font.name}
                          </option>
                        ))}
                      </select>
                    </div>

                    <div className="space-y-1">
                      <label className="text-[11px] text-slate-400">Font Size</label>
                      <div className="flex items-center gap-2">
                        <input
                          type="number"
                          min={8}
                          max={120}
                          value={textFontSize}
                          onChange={(e) => {
                            const size = Number(e.target.value);
                            setTextFontSize(size);
                            updateTextElement(selectedElement.id, {
                              fontSize: size
                            });
                          }}
                          className="w-full rounded-lg border border-slate-800 bg-slate-950 px-2 py-1.5 text-xs text-slate-100 outline-none focus:border-brand-400"
                        />
                      </div>
                    </div>
                  </div>

                  <div className="flex items-center gap-2">
                    <button
                      onClick={() => {
                        const newWeight =
                          (selectedElement as TextElement).fontWeight === "bold"
                            ? "normal"
                            : "bold";
                        setTextFontWeight(newWeight);
                        updateTextElement(selectedElement.id, {
                          fontWeight: newWeight
                        });
                      }}
                      className={`flex-1 rounded-lg border px-2 py-1.5 text-xs transition ${
                        (selectedElement as TextElement).fontWeight === "bold"
                          ? "border-brand-400 bg-slate-900 text-brand-200"
                          : "border-slate-800 bg-slate-950 text-slate-300"
                      }`}
                    >
                      <Bold size={14} className="mx-auto" />
                    </button>
                    <button
                      onClick={() => {
                        const newStyle =
                          (selectedElement as TextElement).fontStyle === "italic"
                            ? "normal"
                            : "italic";
                        setTextFontStyle(newStyle);
                        updateTextElement(selectedElement.id, {
                          fontStyle: newStyle
                        });
                      }}
                      className={`flex-1 rounded-lg border px-2 py-1.5 text-xs transition ${
                        (selectedElement as TextElement).fontStyle === "italic"
                          ? "border-brand-400 bg-slate-900 text-brand-200"
                          : "border-slate-800 bg-slate-950 text-slate-300"
                      }`}
                    >
                      <Italic size={14} className="mx-auto" />
                    </button>
                    <button
                      onClick={() => {
                        const newDeco =
                          (selectedElement as TextElement).textDecoration ===
                          "underline"
                            ? ""
                            : "underline";
                        setTextDecoration(newDeco);
                        updateTextElement(selectedElement.id, {
                          textDecoration: newDeco
                        });
                      }}
                      className={`flex-1 rounded-lg border px-2 py-1.5 text-xs transition ${
                        (selectedElement as TextElement).textDecoration ===
                        "underline"
                          ? "border-brand-400 bg-slate-900 text-brand-200"
                          : "border-slate-800 bg-slate-950 text-slate-300"
                      }`}
                    >
                      <Underline size={14} className="mx-auto" />
                    </button>
                  </div>

                  <div className="space-y-2">
                    <label className="text-[11px] text-slate-400">Text Align</label>
                    <div className="flex gap-2">
                      {(["left", "center", "right"] as const).map((align) => (
                        <button
                          key={align}
                          onClick={() => {
                            setTextAlign(align);
                            updateTextElement(selectedElement.id, {
                              textAlign: align
                            });
                          }}
                          className={`flex-1 rounded-lg border px-2 py-1.5 text-xs transition ${
                            (selectedElement as TextElement).textAlign === align
                              ? "border-brand-400 bg-slate-900 text-brand-200"
                              : "border-slate-800 bg-slate-950 text-slate-300"
                          }`}
                        >
                          {align === "left" && <AlignLeft size={14} className="mx-auto" />}
                          {align === "center" && <AlignCenter size={14} className="mx-auto" />}
                          {align === "right" && <AlignRight size={14} className="mx-auto" />}
                        </button>
                      ))}
                    </div>
                  </div>

                  <div className="space-y-2">
                    <label className="text-[11px] text-slate-400">Text Color</label>
                    <div className="flex items-center gap-2">
                      <input
                        type="color"
                        value={(selectedElement as TextElement).fill}
                        onChange={(e) => {
                          setTextColor(e.target.value);
                          updateTextElement(selectedElement.id, {
                            fill: e.target.value
                          });
                        }}
                        className="h-8 w-12 rounded border border-slate-700 bg-slate-900"
                      />
                      <input
                        type="text"
                        value={(selectedElement as TextElement).fill}
                        onChange={(e) => {
                          setTextColor(e.target.value);
                          updateTextElement(selectedElement.id, {
                            fill: e.target.value
                          });
                        }}
                        className="flex-1 rounded-lg border border-slate-800 bg-slate-950 px-2 py-1 text-xs text-slate-100 outline-none focus:border-brand-400"
                        placeholder="#000000"
                      />
                    </div>
                  </div>
                </div>
              )}

              {/* Image Editor */}
              {selectedElement?.type === "image" && (
                <div className="glass rounded-2xl p-4 space-y-4">
                  <p className="text-xs font-semibold text-slate-100">Image Editor</p>
                  
                  <div className="grid grid-cols-2 gap-2">
                    <div className="space-y-1">
                      <label className="text-[11px] text-slate-400">Width</label>
                      <input
                        type="number"
                        min={50}
                        max={500}
                        value={selectedElement.width}
                        onChange={(e) =>
                          updateElement(selectedElement.id, {
                            width: Number(e.target.value)
                          })
                        }
                        className="w-full rounded-lg border border-slate-800 bg-slate-950 px-2 py-1.5 text-xs text-slate-100 outline-none focus:border-brand-400"
                      />
                    </div>
                    <div className="space-y-1">
                      <label className="text-[11px] text-slate-400">Height</label>
                      <input
                        type="number"
                        min={50}
                        max={500}
                        value={selectedElement.height}
                        onChange={(e) =>
                          updateElement(selectedElement.id, {
                            height: Number(e.target.value)
                          })
                        }
                        className="w-full rounded-lg border border-slate-800 bg-slate-950 px-2 py-1.5 text-xs text-slate-100 outline-none focus:border-brand-400"
                      />
                    </div>
                  </div>

                  <button
                    onClick={() => deleteElement(selectedElement.id)}
                    className="w-full rounded-lg border border-red-800 bg-red-950/20 px-3 py-2 text-xs text-red-300 hover:bg-red-950/40 transition"
                  >
                    Delete Image
                  </button>
                </div>
              )}

              {/* Upload Image */}
              <div className="glass rounded-2xl p-4 space-y-3">
                <p className="text-xs font-semibold text-slate-100 flex items-center gap-2">
                  <ImageIcon size={16} />
                  Upload Image
                </p>
                <input
                  type="file"
                  accept="image/*"
                  onChange={(e) => {
                    const file = e.target.files?.[0];
                    if (!file) return;
                    const url = URL.createObjectURL(file);
                    setUploadedImageUrl(url);
                  }}
                  className="block w-full text-[11px] text-slate-400 file:mr-3 file:rounded-full file:border file:border-slate-700 file:bg-slate-900 file:px-3 file:py-1.5 file:text-[11px] file:text-slate-100 file:hover:bg-slate-800"
                />
                {uploadedImageUrl && (
                  <div className="h-20 w-full overflow-hidden rounded-lg border border-slate-800">
                    <img
                      src={uploadedImageUrl}
                      alt="Uploaded"
                      className="h-full w-full object-contain"
                    />
                  </div>
                )}
                <div className="grid grid-cols-2 gap-2">
                  <div className="space-y-1">
                    <label className="text-[11px] text-slate-400">Width</label>
                    <input
                      type="number"
                      min={50}
                      max={500}
                      value={imageWidth}
                      onChange={(e) => setImageWidth(Number(e.target.value))}
                      className="w-full rounded-lg border border-slate-800 bg-slate-950 px-2 py-1 text-xs text-slate-100 outline-none focus:border-brand-400"
                    />
                  </div>
                  <div className="space-y-1">
                    <label className="text-[11px] text-slate-400">Height</label>
                    <input
                      type="number"
                      min={50}
                      max={500}
                      value={imageHeight}
                      onChange={(e) => setImageHeight(Number(e.target.value))}
                      className="w-full rounded-lg border border-slate-800 bg-slate-950 px-2 py-1 text-xs text-slate-100 outline-none focus:border-brand-400"
                    />
                  </div>
                </div>
              </div>

              {/* Color Themes */}
              <div className="glass rounded-2xl p-4 space-y-3">
                <p className="text-xs font-semibold text-slate-100 flex items-center gap-2">
                  <Palette size={16} />
                  Color Themes
                </p>
                <div className="space-y-2">
                  {COLOR_THEMES.map((theme) => (
                    <div key={theme.name} className="space-y-1">
                      <p className="text-[11px] text-slate-400">{theme.name}</p>
                      <div className="flex gap-2">
                        {theme.colors.map((color) => (
                          <button
                            key={color}
                            onClick={() => {
                              if (selectedElement?.type === "text") {
                                setTextColor(color);
                                updateTextElement(selectedElement.id, {
                                  fill: color
                                });
                              }
                            }}
                            className="h-8 w-8 rounded border-2 border-slate-700 hover:border-brand-400 transition"
                            style={{ backgroundColor: color }}
                            title={color}
                          />
                        ))}
                      </div>
                    </div>
                  ))}
                </div>
              </div>

              {/* Layers Panel */}
              <div className="glass rounded-2xl p-4 space-y-3">
                <p className="text-xs font-semibold text-slate-100 flex items-center gap-2">
                  <Layers size={16} />
                  Layers ({elements.length})
                </p>
                <div className="space-y-1 max-h-48 overflow-y-auto">
                  {elements
                    .slice()
                    .reverse()
                    .map((el) => (
                      <div
                        key={el.id}
                        onClick={() => setSelectedElementId(el.id)}
                        className={`flex items-center justify-between p-2 rounded-lg border transition cursor-pointer ${
                          selectedElementId === el.id
                            ? "border-brand-400 bg-slate-900"
                            : "border-slate-800 hover:bg-slate-950"
                        }`}
                      >
                        <div className="flex items-center gap-2">
                          {el.type === "text" ? (
                            <Type size={14} className="text-slate-400" />
                          ) : (
                            <ImageIcon size={14} className="text-slate-400" />
                          )}
                          <span className="text-[11px] text-slate-200">
                            {el.type === "text"
                              ? (el as TextElement).content.substring(0, 15)
                              : "Image"}
                          </span>
                        </div>
                        <div className="flex items-center gap-1">
                          <button
                            onClick={(e) => {
                              e.stopPropagation();
                              bringToFront(el.id);
                            }}
                            className="p-1 hover:bg-slate-800 rounded"
                            title="Bring to Front"
                          >
                            <Maximize2 size={12} className="text-slate-400" />
                          </button>
                          <button
                            onClick={(e) => {
                              e.stopPropagation();
                              deleteElement(el.id);
                            }}
                            className="p-1 hover:bg-red-950/40 rounded"
                            title="Delete"
                          >
                            <Minus size={12} className="text-red-400" />
                          </button>
                        </div>
                      </div>
                    ))}
                </div>
              </div>
            </>
          ) : (
            <>
              {/* Tee Settings */}
              <StepCard title="1. Material" subtitle="How should it feel on body?">
                <div className="grid grid-cols-2 gap-3">
                  {MATERIALS.map((m) => {
                    const active = m.id === materialId;
                    return (
                      <button
                        key={m.id}
                        onClick={() => setMaterialId(m.id)}
                        className={
                          "rounded-xl border px-3 py-2 text-left text-xs transition " +
                          (active
                            ? "border-brand-400 bg-slate-900/80"
                            : "border-slate-800 bg-slate-950 hover:bg-slate-900")
                        }
                      >
                        <p className="font-semibold text-slate-100">{m.label}</p>
                        <p className="text-[11px] text-slate-400 mt-1">
                          {m.description}
                        </p>
                      </button>
                    );
                  })}
                </div>
              </StepCard>

              <StepCard title="2. Style" subtitle="Pick the silhouette and vibe.">
                <div className="grid grid-cols-2 gap-3">
                  {STYLES.map((s) => {
                    const active = s.id === styleId;
                    return (
                      <button
                        key={s.id}
                        onClick={() => setStyleId(s.id)}
                        className={
                          "rounded-xl border px-3 py-2 text-left text-xs transition " +
                          (active
                            ? "border-brand-400 bg-slate-900/80"
                            : "border-slate-800 bg-slate-950 hover:bg-slate-900")
                        }
                      >
                        <p className="font-semibold text-slate-100">{s.label}</p>
                        <p className="text-[11px] text-slate-400 mt-1">
                          {s.description}
                        </p>
                      </button>
                    );
                  })}
                </div>
              </StepCard>

              <StepCard title="3. Color" subtitle="Set the base color of your tee.">
                <div className="flex flex-wrap gap-3">
                  {COLORS.map((c) => {
                    const active = c.id === colorId;
                    return (
                      <button
                        key={c.id}
                        onClick={() => setColorId(c.id)}
                        className={
                          "flex items-center gap-2 rounded-full border px-2 py-1 text-[11px] transition " +
                          (active
                            ? "border-brand-400 bg-slate-900/80"
                            : "border-slate-800 hover:bg-slate-900")
                        }
                      >
                        <span
                          className="h-5 w-5 rounded-full border border-slate-900"
                          style={{ backgroundColor: c.hex }}
                        />
                        <span className="text-slate-200">{c.label}</span>
                      </button>
                    );
                  })}
                </div>
              </StepCard>

              <StepCard title="4. Size & Quantity">
                <div className="flex flex-wrap items-center gap-4 text-xs text-slate-300">
                  <div className="flex items-center gap-2">
                    <span className="text-slate-400">Size</span>
                    <select
                      value={size}
                      onChange={(e) => setSize(e.target.value)}
                      className="rounded-lg border border-slate-800 bg-slate-950 px-2 py-1 text-xs"
                    >
                      {SIZES.map((s) => (
                        <option key={s} value={s}>
                          {s}
                        </option>
                      ))}
                    </select>
                  </div>
                  <div className="flex items-center gap-2">
                    <span className="text-slate-400">Quantity</span>
                    <input
                      type="number"
                      min={1}
                      max={50}
                      value={quantity}
                      onChange={(e) =>
                        setQuantity(Math.max(1, Number(e.target.value) || 1))
                      }
                      className="w-16 rounded-lg border border-slate-800 bg-slate-950 px-2 py-1 text-xs"
                    />
                  </div>
                </div>
              </StepCard>

              <div className="glass rounded-2xl p-4 space-y-3">
                <label className="block space-y-1">
                  <span className="text-xs text-slate-200">Design notes for production</span>
                  <textarea
                    value={designNotes}
                    onChange={(e) => setDesignNotes(e.target.value)}
                    rows={3}
                    className="w-full rounded-lg border border-slate-800 bg-slate-950 px-2 py-1 text-[11px] text-slate-100 outline-none focus:border-brand-400"
                    placeholder="Special instructions..."
                  />
                </label>
              </div>
            </>
          )}
        </section>

        {/* Center - Canvas Preview */}
        <section className="space-y-4">
          <div className="glass rounded-2xl p-4 space-y-3">
            <div className="flex items-center justify-between">
              <p className="text-xs font-semibold text-slate-200">
                Live Design Preview
              </p>
              <div className="flex items-center gap-2 text-[11px]">
                <button
                  type="button"
                  onClick={() => setViewSide("front")}
                  className={
                    "rounded-full border px-3 py-1 " +
                    (viewSide === "front"
                      ? "border-brand-400 bg-slate-900 text-brand-200"
                      : "border-slate-700 text-slate-300")
                  }
                >
                  Front
                </button>
                <button
                  type="button"
                  onClick={() => setViewSide("back")}
                  className={
                    "rounded-full border px-3 py-1 " +
                    (viewSide === "back"
                      ? "border-brand-400 bg-slate-900 text-brand-200"
                      : "border-slate-700 text-slate-300")
                  }
                >
                  Back
                </button>
              </div>
            </div>

            <div className="aspect-[3/4] rounded-2xl bg-gradient-to-b from-slate-800 to-slate-950 flex items-center justify-center relative">
              {/* T-shirt silhouette */}
              <div
                className="absolute inset-0 flex items-center justify-center"
                style={{
                  backgroundImage: `url("data:image/svg+xml,%3Csvg width='224' height='288' xmlns='http://www.w3.org/2000/svg'%3E%3Cpath d='${
                    isLongSleeve
                      ? "M72 40 L96 32 Q112 28 128 32 L152 40 L184 80 L170 96 L156 84 L152 200 Q150 220 132 232 L92 232 Q74 220 72 200 L68 84 L54 96 L40 80 Z"
                      : "M72 52 L96 38 Q112 34 128 38 L152 52 L184 86 L170 100 L154 88 L152 188 Q150 210 132 222 L92 222 Q74 210 72 188 L70 88 L54 100 L40 86 Z"
                  }" fill='${encodeURIComponent(color.hex)}'/%3E%3C/svg%3E")`,
                  backgroundSize: "contain",
                  backgroundRepeat: "no-repeat",
                  backgroundPosition: "center"
                }}
              />

              {/* Design Canvas */}
              <div className="relative" style={{ width: canvasWidth, height: canvasHeight }}>
                <Stage
                  ref={stageRef}
                  width={canvasWidth}
                  height={canvasHeight}
                  onClick={(e) => {
                    const clickedOnEmpty = e.target === e.target.getStage();
                    if (clickedOnEmpty) {
                      setSelectedElementId(null);
                    }
                  }}
                >
                  <Layer>
                    {elements.map((el) => {
                      if (el.type === "text") {
                        const textEl = el as TextElement;
                        return (
                          <Group
                            key={el.id}
                            id={el.id}
                            x={el.x}
                            y={el.y}
                            rotation={el.rotation}
                            draggable
                            onClick={() => setSelectedElementId(el.id)}
                            onDragEnd={(e) => {
                              updateElement(el.id, {
                                x: e.target.x(),
                                y: e.target.y()
                              });
                            }}
                            onTransformEnd={(e) => {
                              const node = e.target;
                              updateElement(el.id, {
                                x: node.x(),
                                y: node.y(),
                                rotation: node.rotation(),
                                width: node.width() * node.scaleX(),
                                height: node.height() * node.scaleY()
                              });
                              node.scaleX(1);
                              node.scaleY(1);
                            }}
                          >
                            <KonvaText
                              text={textEl.content}
                              fontSize={textEl.fontSize}
                              fontFamily={textEl.fontFamily}
                              fontStyle={textEl.fontStyle}
                              fontWeight={textEl.fontWeight}
                              textDecoration={textEl.textDecoration}
                              fill={textEl.fill}
                              align={textEl.textAlign}
                              width={el.width}
                              height={el.height}
                            />
                          </Group>
                        );
                      } else {
                        const imgEl = el as ImageElement;
                        return (
                          <Group
                            key={el.id}
                            id={el.id}
                            x={el.x}
                            y={el.y}
                            rotation={el.rotation}
                            draggable
                            onClick={() => setSelectedElementId(el.id)}
                            onDragEnd={(e) => {
                              updateElement(el.id, {
                                x: e.target.x(),
                                y: e.target.y()
                              });
                            }}
                            onTransformEnd={(e) => {
                              const node = e.target;
                              updateElement(el.id, {
                                x: node.x(),
                                y: node.y(),
                                rotation: node.rotation(),
                                width: node.width() * node.scaleX(),
                                height: node.height() * node.scaleY()
                              });
                              node.scaleX(1);
                              node.scaleY(1);
                            }}
                          >
                            {imgEl.image && (
                              <KonvaImage
                                image={imgEl.image}
                                width={el.width}
                                height={el.height}
                              />
                            )}
                          </Group>
                        );
                      }
                    })}
                    {selectedElementId && <Transformer ref={transformerRef} />}
                  </Layer>
                </Stage>
              </div>
            </div>

            {/* Canvas Dimensions */}
            <div className="flex items-center gap-2 text-[11px] text-slate-400">
              <span>Canvas:</span>
              <input
                type="number"
                min={200}
                max={600}
                value={canvasWidth}
                onChange={(e) => setCanvasWidth(Number(e.target.value))}
                className="w-16 rounded border border-slate-800 bg-slate-950 px-2 py-1 text-xs text-slate-100"
              />
              <span>×</span>
              <input
                type="number"
                min={200}
                max={800}
                value={canvasHeight}
                onChange={(e) => setCanvasHeight(Number(e.target.value))}
                className="w-16 rounded border border-slate-800 bg-slate-950 px-2 py-1 text-xs text-slate-100"
              />
            </div>
          </div>
        </section>

        {/* Right Panel - Summary & Actions */}
        <section className="space-y-4">
          <div className="glass rounded-2xl p-4 space-y-3 text-xs">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-slate-300">Estimated unit price</p>
                <p className="text-lg font-semibold text-brand-200">
                  ${unitPrice.toFixed(2)}
                </p>
              </div>
              <div>
                <p className="text-[11px] text-slate-400">Quantity</p>
                <p className="text-sm font-semibold text-slate-100">{quantity}</p>
              </div>
              <div>
                <p className="text-[11px] text-slate-400">Estimated total</p>
                <p className="text-sm font-semibold text-slate-100">
                  ${(unitPrice * quantity).toFixed(2)}
                </p>
              </div>
            </div>

            <div className="border-t border-slate-800 pt-3 space-y-1 text-[11px]">
              <p className="text-slate-200 font-semibold">Your build</p>
              <p className="text-slate-400">
                {material.label} · {style.label} · {color.label} · Size {size}
              </p>
              <p className="text-slate-500">
                Design elements: {elements.length} ({designComplexity})
              </p>
            </div>

            <button
              onClick={handleAdd}
              className="mt-2 w-full rounded-full bg-brand-500 py-2 text-xs font-semibold text-white hover:bg-brand-400 transition"
            >
              Add this tee to cart
            </button>
          </div>
        </section>
      </div>
    </div>
  );
}

interface StepCardProps {
  title: string;
  subtitle?: string;
  children: React.ReactNode;
}

function StepCard({ title, subtitle, children }: StepCardProps) {
  return (
    <div className="glass rounded-2xl p-4 space-y-3">
      <div>
        <p className="text-xs font-semibold text-slate-100">{title}</p>
        {subtitle && <p className="text-[11px] text-slate-400">{subtitle}</p>}
      </div>
      {children}
    </div>
  );
}
