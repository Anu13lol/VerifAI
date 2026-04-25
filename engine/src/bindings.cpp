#include <pybind11/pybind11.h>
#include "hash_engine.h"
#include <pybind11/stl.h>
#include <pybind11/numpy.h>


namespace py = pybind11;

// Wrapper to extract the raw pointer from NumPy
uint64_t phash_wrapper(py::array_t<float, py::array::c_style | py::array::forcecast> array, int width, int height) {
    py::buffer_info buf = array.request();
    const float* ptr = static_cast<float*>(buf.ptr);
    return verifai::compute_phash(ptr, width, height);
}

uint64_t dhash_wrapper(py::array_t<float, py::array::c_style | py::array::forcecast> array, int width, int height) {
    py::buffer_info buf = array.request();
    const float* ptr = static_cast<float*>(buf.ptr);
    return verifai::compute_dhash(ptr, width, height);
}
PYBIND11_MODULE(verifai_engine, m) {
    m.doc() = "Verifai - perceptual hashing engine";
    
    //Expose hashing functions
    m.def("compute_phash", &phash_wrapper,
          "Compute Perceptual HASH (pHash) from a flat 1D pixel vector.",
          py::arg("pixels"), py::arg("width"), py::arg("height"));

    m.def("compute_dhash", &dhash_wrapper,
          "Compute Difference HASH (dHash) from a flat 1D pixel vector.",
          py::arg("pixels"), py::arg("width"), py::arg("height"));

    m.def("hamming_dist", &verifai::hamming_dist,
          "Compute the hamming distance between two 64-bit hashes using hardware-level popcount.",
          py::arg("a"), py::arg("b"));
}
