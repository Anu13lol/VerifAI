#include "hash_engine.h"
#include <cmath>
#include <numeric>
#include <stdexcept>
#include <algorithm>

#ifdef _MSC_VER
#include <intrin.h>
#define POPCOUNT64 __popcnt64
#else
#define POPCOUNT64 __builtin_popcountll
#endif

namespace verifai{

const float PI = 3.14159265358979323846f;
const float INV_SQRT2 = 0.7071067811865475f;

GrayImage resize_bilienear(const GrayImage& src, int target_w, int target_h) {
    GrayImage dst(target_w, target_h);
    
    float x_ratio = static_cast<float>(src.width - 1) / target_w;
    float y_ratio = static_cast<float>(src.height - 1) / target_h;

    for (int i = 0; i < target_h; ++i) {
        for (int j = 0; j < target_w; ++j) {
            float src_x = j * x_ratio;
            float src_y = i * y_ratio;

            int x = static_cast<int>(src_x);
            int y = static_cast<int>(src_y);

            float x_diff = src_x - x;
            float y_diff = src_y - y;

            int x_next = std::min(x+1, src.width - 1);
            int y_next = std::min(y+1, src.height - 1);

            float a = src.at(y, x);
            float b = src.at(y, x_next);
            float c = src.at(y_next, x);
            float d = src.at(y_next, x_next);

            float pixel = a * (1 - x_diff) * (1 - y_diff) +
                          b * x_diff * (1 - y_diff) +
                          c * (1 - x_diff) * y_diff +
                          d * x_diff * y_diff;

            dst.at(i, j) = pixel;
        }
    }

    return dst;
}

void apply_dct_8x8(float block[8][8]) {
    float temp[8][8] = {0};

    for (int i = 0; i < 8; ++i) {
        for (int u = 0; u < 8; ++u){
            float sum = 0.0f;
            for (int x = 0; x < 8; ++x) {
                sum += block[i][x] * std::cos(PI * u * (2 * x + 1) / 16.0f);
            }
            float cu = (u == 0) ? INV_SQRT2 : 1.0f;
            temp[i][u] = sum * cu * 0.5f;
        }
    }
    for (int j = 0; j < 8 ; ++j) {
        for (int u = 0; u < 8; ++u){
            float sum = 0.0f;
            for (int y = 0; y < 8; ++y) {
                sum += temp[y][j] * std::cos(PI * u * (2 * y + 1) / 16.0f);
            }
            float cu = (u == 0) ? INV_SQRT2 : 1.0f;
            block[u][j] = sum * cu * 0.5f;
        }
    }
}

uint64_t compute_phash(const float* pixels, int width, int height) {
    GrayImage img(width, height);
    std::copy(pixels, pixels + (width * height), img.data.begin());
    GrayImage resized = resize_bilienear(img, 32, 32);

    float dct_block[8][8];
    for (int i = 0; i < 8; ++i) {
        for (int j = 0; j < 8; ++j) {
            dct_block[i][j] = resized.at(i, j);
        }
    }

    apply_dct_8x8(dct_block);

    float total = 0.0f;
    for (int i = 0; i < 8; ++i) {
        for (int j = 0; j < 8; ++j) {
            if(i == 0 && j == 0) continue;
            total += dct_block [i][j];
        }
    }

    float mean = total / 63.0f;

    uint64_t hash = 0;
    int bit_index = 0;
    for(int i = 0; i < 8; ++i){
        for(int j = 0; j < 8; ++j){
            if (dct_block[i][j] > mean) {
                hash  = hash | (1ULL << bit_index);
            }
            bit_index++;
        }
    }
    return hash;
}

uint64_t compute_dhash(const float* pixels, int width, int height) {
    GrayImage img(width, height);
    std::copy(pixels, pixels + (width * height), img.data.begin());
    GrayImage resized = resize_bilienear(img, 9, 8);

    uint64_t hash = 0;
    int bit_index = 0;

    for (int row = 0; row < 8 ; ++row) {
        for (int col = 0; col < 8; ++col){
            if (resized.at(row, col) > resized.at(row, col + 1)) {
                hash |= (1ULL << bit_index);
            }
            bit_index++;
        }
    }
    return hash;
}

int hamming_dist(uint64_t a, uint64_t b){
    return static_cast<int>(POPCOUNT64(a ^ b));
}

}//namespace verifai