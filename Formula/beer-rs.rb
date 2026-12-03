class BeerRs < Formula
  desc "Terminal beer simulator with sloshing physics and window tracking"
  homepage "https://github.com/RUdolf1517/beer-rs"
  url "https://github.com/RUdolf1517/beer-rs/archive/refs/tags/v0.2.1.tar.gz"
  sha256 "04dfeb430a355ac9b3fa94015981281a8adbca7bc291b91d21b8a5cdf62af108"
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
