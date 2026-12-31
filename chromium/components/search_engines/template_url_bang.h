// Copyright 2026 The Helium Authors
// You can use, redistribute, and/or modify this source code under
// the terms of the GPL-3.0 license that can be found in the LICENSE file.

#ifndef COMPONENTS_SEARCH_ENGINES_TEMPLATE_URL_BANG_H_
#define COMPONENTS_SEARCH_ENGINES_TEMPLATE_URL_BANG_H_

#include <stdint.h>

#include <string>

namespace Bangs {

enum BangCategory {
  BANG_CATEGORY_OTHER = 0,
  BANG_CATEGORY_AI,
};

struct Bang {
  std::string name;
  std::string bang;
  std::string template_url;
  // Last and together, so that they share 8 bytes.
  uint32_t id;
  BangCategory category = BANG_CATEGORY_OTHER;
};

}  // namespace Bangs

#endif  // COMPONENTS_SEARCH_ENGINES_TEMPLATE_URL_BANG_H_
