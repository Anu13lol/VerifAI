#pragma once

#include <vector>
#include <string>
#include <cstdint>

namespace verifai{

struct GrayImage {
    std::vector<float> data;
    int width;
    int height;

    GrayImage(int w, int h) : width(w), height(h), data(w * h, 0.0f) {}

    float& at(int row, int col) {return data[row * width + col]; }
    float  at(int row, int col) const {return data[row * width + col]; }
};

GrayImage resize_bilienear(const GrayImage& src, int target_width, int target_height);
void      apply_dct_8x8(float block[8][8]);

uint64_t compute_phash(const float* pixels, int width, int height);
uint64_t compute_dhash(const float* pixels, int width, int height);

int hamming_dist(uint64_t a, uint64_t b);

}//namespace verifai
