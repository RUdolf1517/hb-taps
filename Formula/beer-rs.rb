class BeerRs < Formula
  desc "Terminal beer simulator with sloshing physics and window tracking"
  homepage "https://github.com/RUdolf1517/beer-rs"
  url "https://github.com/RUdolf1517/beer-rs/archive/refs/tags/v0.2.0.tar.gz"
  sha256 "4b7efb7c21d5dae60d54962636a36b6f57a00e559b86d35b44ecaba699c08490"
  license "GPL-3.0-or-later"

  depends_on "rust" => :build

  def install
    ENV.prepend_path "PATH", Formula["rust"].opt_bin
    system "cargo", "install", *std_cargo_args
    mv bin/"beer", bin/"beer-rs"
  end

  test do
    assert_equal "beer-rs #{version}", shell_output("#{bin}/beer-rs --version").strip
  end
end
