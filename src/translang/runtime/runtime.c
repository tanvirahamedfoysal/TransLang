#include <inttypes.h>
#include <math.h>
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

typedef struct TlStringBuilder TlStringBuilder;

struct TlStringBuilder {
    char *data;
    size_t length;
    size_t capacity;
};

_Noreturn void tl_runtime_error(const char *message) {
    fprintf(stderr, "TransLang runtime error: %s\n", message);
    exit(EXIT_FAILURE);
}

int64_t tl_i64_add(int64_t left, int64_t right) {
    if ((right > 0 && left > INT64_MAX - right) ||
        (right < 0 && left < INT64_MIN - right)) {
        tl_runtime_error("signed integer overflow");
    }
    return left + right;
}

int64_t tl_i64_sub(int64_t left, int64_t right) {
    if ((right < 0 && left > INT64_MAX + right) ||
        (right > 0 && left < INT64_MIN + right)) {
        tl_runtime_error("signed integer overflow");
    }
    return left - right;
}

int64_t tl_i64_mul(int64_t left, int64_t right) {
    if (left > 0) {
        if ((right > 0 && left > INT64_MAX / right) ||
            (right < 0 && right < INT64_MIN / left)) {
            tl_runtime_error("signed integer overflow");
        }
    } else if (left < 0) {
        if ((right > 0 && left < INT64_MIN / right) ||
            (right < 0 && right < INT64_MAX / left)) {
            tl_runtime_error("signed integer overflow");
        }
    }
    return left * right;
}

int64_t tl_i64_div(int64_t left, int64_t right) {
    if (right == 0) {
        tl_runtime_error("integer division by zero");
    }
    if (left == INT64_MIN && right == -1) {
        tl_runtime_error("signed integer overflow");
    }
    return left / right;
}

int64_t tl_i64_mod(int64_t left, int64_t right) {
    if (right == 0) {
        tl_runtime_error("integer modulo by zero");
    }
    if (left == INT64_MIN && right == -1) {
        tl_runtime_error("signed integer overflow");
    }
    return left % right;
}

int64_t tl_i64_neg(int64_t value) {
    if (value == INT64_MIN) {
        tl_runtime_error("signed integer overflow");
    }
    return -value;
}

int64_t tl_float_to_i64(double value) {
    if (!isfinite(value) || value < -0x1p63 || value >= 0x1p63) {
        tl_runtime_error("float-to-int conversion is outside the int64 range");
    }
    return (int64_t)value;
}

double tl_f64_div(double left, double right) {
    if (right == 0.0) {
        tl_runtime_error("float division by zero");
    }
    return left / right;
}

void tl_print_i64(int64_t value) {
    printf("%" PRId64 "\n", value);
}

void tl_print_f64(double value) {
    printf("%.17g\n", value);
}

void tl_print_string(const char *value) {
    if (value == NULL) {
        tl_runtime_error("attempted to print a null string");
    }
    printf("%s\n", value);
}

void tl_print_bool(bool value) {
    puts(value ? "true" : "false");
}

static void tl_string_builder_reserve(struct TlStringBuilder *builder,
                                      size_t additional) {
    if (additional > SIZE_MAX - builder->length - 1) {
        tl_runtime_error("formatted string is too large");
    }
    size_t required = builder->length + additional + 1;
    if (required <= builder->capacity) {
        return;
    }

    size_t capacity = builder->capacity == 0 ? 16 : builder->capacity;
    while (capacity < required) {
        if (capacity > SIZE_MAX / 2) {
            capacity = required;
            break;
        }
        capacity *= 2;
    }

    char *data = realloc(builder->data, capacity);
    if (data == NULL) {
        tl_runtime_error("out of memory while building formatted string");
    }
    builder->data = data;
    builder->capacity = capacity;
}

TlStringBuilder *tl_string_builder_create(void) {
    struct TlStringBuilder *builder = malloc(sizeof(*builder));
    if (builder == NULL) {
        tl_runtime_error("out of memory while creating formatted string");
    }
    builder->data = NULL;
    builder->length = 0;
    builder->capacity = 0;
    tl_string_builder_reserve(builder, 0);
    builder->data[0] = '\0';
    return builder;
}

static void tl_string_builder_append_bytes(struct TlStringBuilder *builder,
                                           const char *text, size_t length) {
    tl_string_builder_reserve(builder, length);
    memcpy(builder->data + builder->length, text, length);
    builder->length += length;
    builder->data[builder->length] = '\0';
}

void tl_string_builder_append_text(TlStringBuilder *builder, const char *text) {
    if (builder == NULL || text == NULL) {
        tl_runtime_error("invalid formatted string value");
    }
    tl_string_builder_append_bytes(builder, text, strlen(text));
}

void tl_string_builder_append_i64(TlStringBuilder *builder, int64_t value) {
    char buffer[32];
    int length = snprintf(buffer, sizeof(buffer), "%" PRId64, value);
    if (length < 0 || (size_t)length >= sizeof(buffer)) {
        tl_runtime_error("could not format integer value");
    }
    tl_string_builder_append_bytes(builder, buffer, (size_t)length);
}

void tl_string_builder_append_f64(TlStringBuilder *builder, double value) {
    char buffer[64];
    int length = snprintf(buffer, sizeof(buffer), "%.17g", value);
    if (length < 0 || (size_t)length >= sizeof(buffer)) {
        tl_runtime_error("could not format float value");
    }
    tl_string_builder_append_bytes(builder, buffer, (size_t)length);
}

void tl_string_builder_append_bool(TlStringBuilder *builder, bool value) {
    const char *text = value ? "true" : "false";
    tl_string_builder_append_bytes(builder, text, strlen(text));
}

char *tl_string_builder_finish(TlStringBuilder *builder) {
    if (builder == NULL) {
        tl_runtime_error("invalid formatted string builder");
    }
    char *result = builder->data;
    free(builder);
    return result;
}
