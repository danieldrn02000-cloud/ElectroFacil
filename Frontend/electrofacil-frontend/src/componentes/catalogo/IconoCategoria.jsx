import { urlArchivo } from "../../services/clienteHttp.js";

// La misma referencia del backend se usa en catálogo y sidebar; nunca insertar SVG como HTML.
export default function IconoCategoria({ referencia }) {
  return referencia ? <img className="icono-categoria" src={urlArchivo(referencia)} alt="" aria-hidden="true" /> : <span className="icono-categoria icono-vacio" aria-hidden="true" />;
}
